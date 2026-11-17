"""Công cụ toolkit 0.2.0; xem hướng dẫn sử dụng trong docs/."""
from __future__ import annotations
import argparse
import json
import os
import uuid
from pathlib import Path
try:
    from .common import configure_output, reject_symlinks
    from .task_config import load_task
    from .workflow_engine import run_workflow
except ImportError:
    from common import configure_output, reject_symlinks
    from task_config import load_task
    from workflow_engine import run_workflow

def main(argv: list[str] | None=None) -> int:
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--task-json', required=True)
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args(argv)
    try:
        if os.environ.get('AGENT_WORKFLOW_ACTIVE'):
            raise ValueError('Không gọi lồng workflow từ bên trong một workflow đang chạy.')
        root = args.root.absolute()
        reject_symlinks(root)
        task = load_task(root, args.task_json)
        if not args.execute:
            print(json.dumps({'preview': True, 'task': task, 'note': 'Chưa gọi AI hoặc chạy checks.'}, ensure_ascii=False, indent=2))
            return 0
        runs = root / '.runs'
        reject_symlinks(runs)
        runs.mkdir(exist_ok=True)
        lock = runs / 'workflow.lock'
        reject_symlinks(lock)
        try:
            handle = lock.open('x', encoding='utf-8')
        except FileExistsError as exc:
            raise ValueError('Thao tác không hợp lệ; kiểm đường dẫn, dữ liệu hoặc trạng thái khóa. ') from exc
        try:
            with handle:
                handle.write(str(os.getpid()))
                handle.flush()
                result = run_workflow(root, task, runs / f"{task['id']}-{uuid.uuid4().hex[:8]}")
        finally:
            lock.unlink(missing_ok=True)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result['verified'] else 1
    except (OSError, ValueError) as exc:
        print(json.dumps({'state': 'BLOCKED', 'verified': False, 'error': str(exc)}, ensure_ascii=False))
        return 1
if __name__ == '__main__':
    raise SystemExit(main())
