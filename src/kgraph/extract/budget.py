"""Pricing, token accounting and the append-only extraction ledger."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
import logging
import math
import os
from pathlib import Path
from uuid import uuid4

from pydantic import BaseModel, Field
import yaml

ROOT = Path(__file__).resolve().parents[3]
PRICING = ROOT / "config" / "llm_pricing.yaml"
DEFAULT_LEDGER = Path("data/cache/llm_cost_ledger.jsonl")
KST = timezone(timedelta(hours=9))
logger = logging.getLogger(__name__)
ZERO = Decimal(0)
MILLION = Decimal(1_000_000)


class ModelPrice(BaseModel):
    model_id: str | None
    family: str
    input_per_mtok: Decimal = Field(gt=0)
    output_per_mtok: Decimal = Field(gt=0)
    batch_discount: Decimal = Field(gt=0, le=1)
    source: str
    checked_at: str
    max_output_tokens: int | None = Field(gt=0)
    context_tokens: int | None = Field(gt=0)
    price_tier_max_input_tokens: int | None = Field(gt=0)

    def cost(self, input_tokens: int, output_tokens: int, *, batch: bool = False) -> Decimal:
        amount = (input_tokens * self.input_per_mtok + output_tokens * self.output_per_mtok) / MILLION
        return amount * self.batch_discount if batch else amount


class Limits(BaseModel):
    alert_usd: Decimal = Field(gt=0)
    cap_usd: Decimal = Field(gt=0)


class Pricing(BaseModel):
    limits: Limits
    chars_to_tokens: float = Field(gt=0, allow_inf_nan=False)
    max_input_chars: int = Field(gt=0)
    max_tokens: int = Field(gt=0)
    large_chunk_chars: int = Field(gt=0)
    large_chunk_max_tokens: int = Field(gt=0)
    retry_max_tokens: int = Field(gt=0)
    models: list[ModelPrice]

    def for_model(self, model_id: str) -> ModelPrice:
        found = [model for model in self.models if model_id and model.model_id == model_id]
        if len(found) != 1 or found[0].max_output_tokens is None or found[0].context_tokens is None:
            raise ValueError("Configured model pricing and token limits are required.")
        return found[0]

    def estimate_input(self, prompt: str, tool: dict, text: str) -> int:
        schema = json.dumps(tool, ensure_ascii=False, separators=(",", ":"))
        return math.ceil((len(prompt) + len(schema) + len(text)) * self.chars_to_tokens)


def load_pricing(path: Path = PRICING) -> Pricing:
    result = Pricing.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    if result.limits.alert_usd >= result.limits.cap_usd:
        raise ValueError("The alert must be lower than the cumulative cap.")
    return result


class Usage(BaseModel):
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    cache_creation_input_tokens: int = Field(default=0, ge=0)
    cache_read_input_tokens: int = Field(default=0, ge=0)

    @property
    def billable_input(self) -> int:
        return self.input_tokens + self.cache_creation_input_tokens + self.cache_read_input_tokens


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


class Ledger:
    def __init__(self, path: Path = DEFAULT_LEDGER):
        self.path = Path(path)
        self.alert_path = self.path.with_name("llm_budget_alert.json")
        self._stamp: tuple[int, int] | None = None
        self._rows: list[dict] = []
        self._total = ZERO
        self._alerted = False
        self._recorded_batches: set[tuple[str, str]] = set()

    def _file_stamp(self) -> tuple[int, int] | None:
        try:
            stat = self.path.stat()
        except FileNotFoundError:
            return None
        return stat.st_mtime_ns, stat.st_size

    def _refresh(self) -> None:
        stamp = self._file_stamp()
        if stamp == self._stamp:
            return
        entries = [json.loads(line, parse_float=Decimal)
                   for line in self.path.read_text(encoding="utf-8").splitlines()] if stamp else []
        total = ZERO
        for row in entries:
            amount = Decimal(str(row["usd"]))
            if not amount.is_finite() or amount < 0:
                raise ValueError("Invalid ledger amount.")
            total += amount
        self._rows, self._total = entries, total
        self._alerted = any(row["kind"] == "ALERT_50PCT" for row in entries)
        self._recorded_batches = {(row["run_id"], row["chunk_id"]) for row in entries
                                  if row["kind"] == "BATCH_RESULT"}
        self._stamp = stamp

    def entries(self) -> list[dict]:
        self._refresh()
        return [row.copy() for row in self._rows]

    def total(self) -> Decimal:
        self._refresh()
        return self._total

    def _append(self, row: dict) -> None:
        self._refresh()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as output:
            output.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
            output.flush()
        self._rows.append(row)
        self._total += Decimal(str(row["usd"]))
        self._alerted |= row["kind"] == "ALERT_50PCT"
        if row["kind"] == "BATCH_RESULT":
            self._recorded_batches.add((row["run_id"], row["chunk_id"]))
        self._stamp = self._file_stamp()

    def record(self, *, run_id: str, mode: str, price: ModelPrice, prompt_version: str,
               chunk_id: str, usage: Usage, alert_usd: Decimal) -> tuple[Decimal, bool]:
        batch = mode == "batch"
        kind = "BATCH_RESULT" if batch else "CALL"
        self._refresh()
        if batch and (run_id, chunk_id) in self._recorded_batches:
            return ZERO, False
        cost = price.cost(usage.billable_input, usage.output_tokens, batch=batch)
        ts = datetime.now(KST).isoformat(timespec="seconds")
        row = {"ts": ts, "run_id": run_id, "kind": kind, "mode": mode, "model": price.model_id,
               "prompt_version": prompt_version, "chunk_id": chunk_id, **usage.model_dump(),
               "usd": str(cost), "price_key": price.model_id}
        self._append(row)
        total = self._total
        alerted = total >= alert_usd and not self._alerted
        if alerted:
            alert = {"total_usd": str(total), "run_id": run_id, "ts": ts}
            write_json(self.alert_path, alert)
            self._append(row | Usage().model_dump() | {"kind": "ALERT_50PCT", "chunk_id": None, "usd": "0"})
            logger.warning("Anthropic cumulative spend reached $%s (total $%s).", alert_usd, total)
        return cost, alerted

    @contextmanager
    def exclusive(self):
        """Serialize CLI runs that share a ledger, including submitted batches."""
        lock = self.path.with_suffix(self.path.suffix + ".lock")
        lock.parent.mkdir(parents=True, exist_ok=True)
        with lock.open("a+b") as handle:
            handle.seek(0)
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as error:
                raise RuntimeError("Another extraction run is using this ledger.") from error
            yield

