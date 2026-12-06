# -*- coding: utf-8 -*-
"""YOLO 目标检测封装。支持行人检测和商品检测（同一模型多类别，或两个独立模型）。"""
import os

from ultralytics import YOLO


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Detector:
    def __init__(
        self,
        model_path: str = None,
        person_conf: float = 0.25,
        product_conf: float = 0.35,
        person_classes: list = None,
        product_classes: list = None,
    ):
        """
        model_path      : YOLO 权重路径，默认使用 models/yolov8n.pt
        person_conf     : 行人检测置信度阈值
        product_conf    : 商品检测置信度阈值
        person_classes  : 行人类别 ID 列表，COCO 默认 [0]
        product_classes : 商品类别 ID 列表，微调模型时传入对应 ID
                          None 表示与行人用同一模型时不单独过滤
        """
        if model_path is None:
            model_path = os.path.join(BASE_DIR, "models", "yolov8n.pt")

        self.model = YOLO(model_path)
        self.person_conf = person_conf
        self.product_conf = product_conf
        self.person_classes = person_classes if person_classes is not None else [0]
        # product_classes=None 时使用自定义模型，不过滤类别
        self.product_classes = product_classes

    def detect(self, frame):
        """
        对单帧运行检测，返回：
            persons  : list of {"box": [x1,y1,x2,y2], "conf": float}
            products : list of {"box": [x1,y1,x2,y2], "conf": float, "cls": int, "name": str}
        """
        results = self.model(
            frame,
            conf=min(self.person_conf, self.product_conf),
            verbose=False,
        )[0]

        persons = []
        products = []

        if results.boxes is None:
            return persons, products

        boxes = results.boxes.xyxy.cpu().numpy()
        confs = results.boxes.conf.cpu().numpy()
        clss  = results.boxes.cls.cpu().numpy().astype(int)
        names = results.names   # {cls_id: name}

        for box, conf, cls in zip(boxes, confs, clss):
            x1, y1, x2, y2 = map(int, box)

            if cls in self.person_classes and conf >= self.person_conf:
                persons.append({"box": [x1, y1, x2, y2], "conf": float(conf)})
            elif self.product_classes is None or cls in self.product_classes:
                if conf >= self.product_conf:
                    products.append({
                        "box": [x1, y1, x2, y2],
                        "conf": float(conf),
                        "cls": cls,
                        "name": names.get(cls, str(cls)),
                    })

        return persons, products
