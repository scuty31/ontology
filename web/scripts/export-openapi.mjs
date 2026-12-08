import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../../', import.meta.url));
const python = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python';
const script = [
  'import json',
  'from pathlib import Path',
  'from kgraph.api.main import app',
  'Path("web/openapi.json").write_text(json.dumps(app.openapi(), ensure_ascii=False, indent=1) + "\\n", encoding="utf-8", newline="\\n")',
].join('\n');
const result = spawnSync(python, ['-c', script], { cwd: root, stdio: 'inherit' });
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
