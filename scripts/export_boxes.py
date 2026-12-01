"""Ghi ai_images/boxes.xml (CVAT for images 1.1, đúng định dạng nút "Tải XML" của trình gán nhãn)
từ file box đã duyệt, rồi đọc lại bằng parse_xml để chắc `label_ai.py --resume` mở được.

    python scripts/export_boxes.py out/boxes_reviewed.json

JSON: {"g1_01.png": [{"label": "person", "bounds": [xtl, ytl, xbr, ybr], "occluded": 0|1,
                       "truncated": true|false}, ...], ...}
"""
import json
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from simkit.cvat import parse_xml, write_xml  # noqa: E402
from simkit.labels import ROAD  # noqa: E402

TITLE = "Day17-ai-images"


def main():
    reviewed = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    sizes = {}
    for path in sorted((ROOT / "ai_images").glob("*.png")):
        with Image.open(path) as image:
            sizes[path.name] = image.size
    missing = sizes.keys() - reviewed.keys()
    extra = reviewed.keys() - sizes.keys()
    if missing or extra:
        sys.exit(f"Thiếu: {sorted(missing)} · Thừa: {sorted(extra)}")
    found = {}
    for name, boxes in reviewed.items():
        w, h = sizes[name]
        rows = []
        for b in boxes:
            x1, y1, x2, y2 = (round(float(v), 1) for v in b["bounds"])
            x1, y1, x2, y2 = max(0.0, x1), max(0.0, y1), min(float(w), x2), min(float(h), y2)
            assert b["label"] in ROAD and x2 - x1 >= 1 and y2 - y1 >= 1, (name, b)
            truncated = b.get("truncated", x1 <= 1 or y1 <= 1 or x2 >= w - 1 or y2 >= h - 1)
            rows.append({"label": b["label"], "bounds": [x1, y1, x2, y2], "occluded": str(int(b.get("occluded", 0))),
                         "attributes": {"truncated": str(bool(truncated)).lower(), "source": "fixed"}})
        found[name] = rows
    out = ROOT / "ai_images/boxes.xml"
    write_xml(out, TITLE, sizes, found)
    back = parse_xml(out, TITLE, sizes, ROAD)
    count = Counter(b["label"] for boxes in back.values() for b in boxes)
    occluded = sum(b["occluded"] == "1" for boxes in back.values() for b in boxes)
    print(f"{out}: {len(back)} ảnh, {sum(count.values())} box {dict(count)}, occluded {occluded}")


if __name__ == "__main__":
    main()
