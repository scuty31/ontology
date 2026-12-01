"""JSONL 입출력 (F-00). 한 줄에 모델 1개, UTF-8, 줄바꿈 LF."""
from __future__ import annotations

import os
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


def write_jsonl(path: Path, records: Iterable[BaseModel]) -> int:
    """레코드를 JSONL로 쓴다(상위 디렉터리 자동 생성, 임시 파일 후 교체). 쓴 줄 수를 반환."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    count = 0
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(rec.model_dump_json())
            f.write("\n")
            count += 1
    os.replace(tmp, path)
    return count


def read_jsonl(path: Path, model: type[T]) -> Iterator[T]:
    """JSONL을 모델로 읽는다(빈 줄 무시). 검증 오류에는 파일·줄 번호 노트가 붙는다."""
    path = Path(path)
    with open(path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                yield model.model_validate_json(line)
            except ValidationError as e:
                e.add_note(f"{path}:{lineno}")
                raise
