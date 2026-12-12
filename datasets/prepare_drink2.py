# -*- coding: utf-8 -*-
"""用 drink2（摄像头实时采集）重建训练集并自动预标注。"""
import glob
import os
import random
import shutil
import sys

from ultralytics import YOLO

sys.stdout.reconfigure(encoding="utf-8")

base = "datasets"
raw = os.path.join(base, "raw", "drink2")

# 读训练商品名（前端「商品管理」页设置）
product_name = "统一柚见倾心"  # 默认
name_file = os.path.join(base, "product_name.txt")
if os.path.isfile(name_file):
    with open(name_file, "r", encoding="utf-8") as f:
        n = f.read().strip()
        if n:
            product_name = n
print("训练商品名：", product_name)

# 1. 清空旧数据集
for d in ["images/train", "images/val", "labels/train", "labels/val"]:
    p = os.path.join(base, d)
    if os.path.exists(p):
        shutil.rmtree(p)
    os.makedirs(p, exist_ok=True)

# 2. 划分 train/val
files = sorted(os.listdir(raw))
random.seed(42)
random.shuffle(files)
n_val = max(1, int(len(files) * 0.15))
val_files = files[:n_val]
train_files = files[n_val:]
for f in train_files:
    shutil.copy(os.path.join(raw, f), os.path.join(base, "images/train", f))
for f in val_files:
    shutil.copy(os.path.join(raw, f), os.path.join(base, "images/val", f))
print("划分：train %d 张，val %d 张" % (len(train_files), len(val_files)))

# 3. 自动预标注（bottle → class 0）
model = YOLO("vision/models/yolov8n.pt")
BOTTLE_ID = 39


def annotate(img_dir, label_dir):
    fs = sorted(glob.glob(os.path.join(img_dir, "*.jpg")))
    hit = 0
    for f in fs:
        r = model(f, conf=0.25, verbose=False)[0]
        h, w = r.orig_shape[:2]
        lines = []
        if r.boxes is not None:
            for box in r.boxes:
                if int(box.cls[0]) != BOTTLE_ID:
                    continue
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                cx = (x1 + x2) / 2 / w
                cy = (y1 + y2) / 2 / h
                bw = (x2 - x1) / w
                bh = (y2 - y1) / h
                lines.append("0 %.6f %.6f %.6f %.6f" % (cx, cy, bw, bh))
        base = os.path.splitext(os.path.basename(f))[0]
        with open(os.path.join(label_dir, base + ".txt"), "w", encoding="utf-8") as fp:
            fp.write("\n".join(lines))
        if lines:
            hit += 1
    print("%s : %d/%d 有标注" % (img_dir, hit, len(fs)))


annotate(os.path.join(base, "images/train"), os.path.join(base, "labels/train"))
annotate(os.path.join(base, "images/val"), os.path.join(base, "labels/val"))

# 生成 data.yaml（用训练商品名）
yaml_content = (
    "path: %s\n"
    "train: images/train\n"
    "val: images/val\n\n"
    "names:\n"
    "  0: %s\n"
) % (os.path.abspath(base), product_name)
with open(os.path.join(base, "data.yaml"), "w", encoding="utf-8") as fp:
    fp.write(yaml_content)
print("data.yaml 已生成，商品名：", product_name)
print("完成")
