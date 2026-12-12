# -*- coding: utf-8 -*-
"""读训练商品名，训练 YOLO 模型，并复制 best.pt 到 vision/models/。

商品名从前端「商品管理」页设置，存在 datasets/product_name.txt。
训练输出目录自动用商品名命名：runs/detect/<商品名>/。
"""
import os
import shutil
import sys

from ultralytics import YOLO

sys.stdout.reconfigure(encoding="utf-8")

# 读训练商品名
product_name = "drink"
name_file = os.path.join("datasets", "product_name.txt")
if os.path.isfile(name_file):
    with open(name_file, "r", encoding="utf-8") as f:
        n = f.read().strip()
        if n:
            product_name = n

print("训练商品名：", product_name)
print("输出目录：runs/detect/%s/" % product_name)

YOLO("vision/models/yolov8n.pt").train(
    data="datasets/data.yaml",
    epochs=50,
    imgsz=640,
    device="cpu",
    name=product_name,
)

# 复制 best.pt 到 vision/models/
src = os.path.join("runs", "detect", product_name, "weights", "best.pt")
dst = os.path.join("vision", "models", "best.pt")
if os.path.isfile(src):
    shutil.copy(src, dst)
    print("已复制 best.pt 到", dst)
else:
    print("未找到训练产物：", src)

# 保存已训练的商品名（供前端「商品管理」页显示）
with open(os.path.join("datasets", "trained_name.txt"), "w", encoding="utf-8") as f:
    f.write(product_name)
print("已训练商品名：", product_name)
