"""Công cụ toolkit 0.2.0; xem hướng dẫn sử dụng trong docs/."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
try:
    from .common import configure_output, reject_symlinks
except ImportError:
    from common import configure_output, reject_symlinks

def select_skills(root: Path, packs: list[str] | None=None) -> set[str] | None:
    """Chọn skill theo gói, kèm lõi."""
    if not packs:
        return None
    path = root / 'packs.json'
    reject_symlinks(path)
    data = json.loads(path.read_text(encoding='utf-8'))
    if data.get('schema_version') != 1 or not isinstance(data.get('packs'), dict):
        raise ValueError('Thao tác không hợp lệ; kiểm đường dẫn, dữ liệu hoặc trạng thái khóa. ')
    selected: set[str] = set()
    for name in ['core', *packs]:
        if name not in data['packs']:
            raise ValueError(f'Thao tác không hợp lệ; kiểm đường dẫn, dữ liệu hoặc trạng thái khóa. {name}')
        members = data['packs'][name]
        if not isinstance(members, list) or not all((isinstance(v, str) for v in members)):
            raise ValueError(f'Thao tác không hợp lệ; kiểm đường dẫn, dữ liệu hoặc trạng thái khóa. {name}')
        selected.update(members)
    if any((not (root / 'skills' / name / 'SKILL.md').is_file() for name in selected)):
        raise ValueError('Thao tác không hợp lệ; kiểm đường dẫn, dữ liệu hoặc trạng thái khóa. ')
    return selected

def main() -> int:
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    data = json.loads((args.root / 'packs.json').read_text(encoding='utf-8'))
    for name in data['packs']:
        selected = select_skills(args.root, [name])
        print(f'{name}: {len(selected or [])} skill (gồm lõi)')
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
