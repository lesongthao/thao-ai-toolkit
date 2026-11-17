"""Lập chỉ mục references; không tự nâng mức kiểm chứng."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
try:
    from .common import configure_output
except ImportError:
    from common import configure_output


def build_index(root: Path) -> dict:
    items = []
    for path in sorted((root / "skills").glob("*/references/*.md")):
        text = path.read_text(encoding="utf-8-sig")
        urls = sorted(set(re.findall(r"https://[^\s)>]+", text)))
        items.append({"path": path.relative_to(root).as_posix(),
                      "status": "needs_review" if urls else "needs_source",
                      "source_urls": urls, "verified": False})
    return {"schema_version": 1, "note": "URLs được trích từ tệp, chưa kiểm nội dung/giấy phép.",
            "references": items}


def main() -> int:
    configure_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    data = build_index(args.root)
    path = args.root / "reference-index.json"
    if args.apply:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{'Đã ghi' if args.apply else 'Xem trước'}: {len(data['references'])} references")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
