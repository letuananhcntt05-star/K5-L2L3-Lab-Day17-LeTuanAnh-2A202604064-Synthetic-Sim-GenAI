"""Gán box sơ bộ cho ảnh bằng YOLOv5s (COCO, ONNX) qua OpenCV DNN, rồi người duyệt sửa lại.

    python scripts/prelabel_ai.py [thư_mục_ảnh]      (mặc định ai_images/)

Cần out/det/yolov5s.onnx (https://github.com/ultralytics/yolov5/releases/download/v7.0/yolov5s.onnx).
Ghi out/prelabel.json và ảnh overlay đánh số box trong out/prelabel/ để rà từng ảnh.
COCO person → person; car, truck → car; bus → bus. Bỏ box dưới 20×20 px.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
COCO = {0: "person", 2: "car", 7: "car", 5: "bus"}
COLORS = {"person": (0, 0, 255), "car": (255, 255, 0), "bus": (0, 255, 255)}
SIZE, CONF, NMS, MIN_SIDE = 640, 0.35, 0.45, 20


def detect(net, image):
    h, w = image.shape[:2]
    scale = SIZE / max(h, w)
    canvas = np.full((SIZE, SIZE, 3), 114, np.uint8)
    canvas[:round(h * scale), :round(w * scale)] = cv2.resize(image, (round(w * scale), round(h * scale)))
    net.setInput(cv2.dnn.blobFromImage(canvas, 1 / 255, swapRB=True))
    rows = net.forward()[0].astype(np.float32)
    rows = rows[rows[:, 4] > 0.1]
    cls = rows[:, 5:].argmax(1)
    score = rows[:, 4] * rows[:, 5:].max(1)
    found = []
    for c in COCO:
        keep = (cls == c) & (score > CONF)
        boxes = [[float(x - bw / 2), float(y - bh / 2), float(bw), float(bh)]
                 for x, y, bw, bh in rows[keep, :4] / scale]
        scores = score[keep].tolist()
        for i in np.array(cv2.dnn.NMSBoxes(boxes, scores, CONF, NMS)).flatten():
            x, y, bw, bh = boxes[i]
            x1, y1 = max(0.0, x), max(0.0, y)
            x2, y2 = min(float(w), x + bw), min(float(h), y + bh)
            if x2 - x1 >= MIN_SIDE and y2 - y1 >= MIN_SIDE:
                found.append({"label": COCO[c], "coco": int(c),
                              "bounds": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
                              "score": round(scores[i], 2)})
    # Gộp car/truck trùng nhau sau khi map về cùng lớp car
    found.sort(key=lambda b: -b["score"])
    merged = []
    for b in found:
        if all(b["label"] != m["label"] or iou(b["bounds"], m["bounds"]) < NMS for m in merged):
            merged.append(b)
    return sorted(merged, key=lambda b: b["bounds"][0])


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "ai_images"
    net = cv2.dnn.readNetFromONNX(str(ROOT / "out/det/yolov5s.onnx"))
    out = ROOT / "out/prelabel"
    out.mkdir(parents=True, exist_ok=True)
    result = {}
    for path in sorted(folder.glob("*.png")):
        image = cv2.imread(str(path))
        boxes = detect(net, image)
        result[path.name] = boxes
        for i, b in enumerate(boxes):
            x1, y1, x2, y2 = map(round, b["bounds"])
            cv2.rectangle(image, (x1, y1), (x2, y2), COLORS[b["label"]], 1)
            cv2.putText(image, f"{i}{b['label'][0]}", (x1 + 1, y1 + 11), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                        COLORS[b["label"]], 1)
        cv2.imwrite(str(out / path.name), image)
        print(path.name, len(boxes), " ".join(f"{b['label']}:{b['score']}" for b in boxes))
    (ROOT / "out/prelabel.json").write_text(json.dumps(result, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
