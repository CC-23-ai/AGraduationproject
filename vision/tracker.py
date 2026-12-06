# -*- coding: utf-8 -*-
"""BoT-SORT 多目标跟踪封装。"""
import os

from ultralytics import YOLO


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Tracker:
    def __init__(self, model_path: str = None, tracker_config: str = None, conf: float = 0.25):
        if model_path is None:
            model_path = os.path.join(BASE_DIR, "models", "yolov8n.pt")
        if tracker_config is None:
            tracker_config = os.path.join(BASE_DIR, "botsort_custom.yaml")

        self.model = YOLO(model_path)
        self.tracker_config = tracker_config
        self.conf = conf

    def update(self, frame, classes: list = None):
        """
        对单帧运行检测+跟踪，返回：
            list of {
                "track_id": int,
                "box": [x1, y1, x2, y2],
                "conf": float,
                "cls": int,
            }
        """
        kwargs = dict(
            persist=True,
            tracker=self.tracker_config,
            conf=self.conf,
            verbose=False,
        )
        if classes is not None:
            kwargs["classes"] = classes

        result = self.model.track(frame, **kwargs)[0]

        tracks = []
        if result.boxes is None or result.boxes.id is None:
            return tracks

        boxes    = result.boxes.xyxy.cpu().numpy()
        ids      = result.boxes.id.int().cpu().tolist()
        confs    = result.boxes.conf.cpu().numpy()
        clss     = result.boxes.cls.cpu().numpy().astype(int)

        for box, track_id, conf, cls in zip(boxes, ids, confs, clss):
            x1, y1, x2, y2 = map(int, box)
            tracks.append({
                "track_id": track_id,
                "box": [x1, y1, x2, y2],
                "conf": float(conf),
                "cls": int(cls),
            })

        return tracks
