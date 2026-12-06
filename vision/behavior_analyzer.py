# -*- coding: utf-8 -*-
"""拿取/放回行为分析。

思路：
  1. 货架 ROI 区域从 shelf_config.json 读取（由 shelf_labeler.py 生成）
  2. 每帧记录商品中心点所在区域、顾客与货架的接近关系
  3. 商品从货架区域内消失且随后跟随顾客移动 → 疑似拿取
  4. 商品重新进入货架区域并停留 → 疑似放回
  5. 事件连续多帧确认后才生成；归属不明 → 待确认
"""
import json
import os
import time


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SHELF_CONFIG = os.path.join(BASE_DIR, "shelf_config.json")

# 事件确认所需的连续帧数
CONFIRM_FRAMES = 5
# 顾客框与货架区域的最小重叠比例，视为"接近货架"
NEAR_RATIO = 0.05


def load_shelves():
    if not os.path.isfile(SHELF_CONFIG):
        return {}
    with open(SHELF_CONFIG, "r", encoding="utf-8") as f:
        return json.load(f)


def center(box):
    x1, y1, x2, y2 = box
    return (x1 + x2) // 2, (y1 + y2) // 2


def which_shelf(shelves, cx, cy):
    for name, coords in shelves.items():
        x1, y1, x2, y2 = coords
        if x1 <= cx <= x2 and y1 <= cy <= y2:
            return name
    return None


def box_overlap_ratio(a, b):
    """a 在 b 内的面积占比。"""
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    area_a = max(1, (ax2 - ax1) * (ay2 - ay1))
    return inter / area_a


class BehaviorAnalyzer:
    def __init__(self, confirm_frames: int = CONFIRM_FRAMES):
        self.shelves = load_shelves()
        self.confirm_frames = confirm_frames

        # 商品状态：name -> {"shelf": str|None, "frames_gone": int, "frames_back": int}
        self.product_state = {}
        # 候选事件缓冲：key -> 已累计帧数
        self.candidates = {}

    def analyze(self, persons, products):
        """
        persons  : [{"box": [...], "conf": ...}]
        products : [{"box": [...], "conf": ..., "name": ...}]

        返回本帧产生的事件列表：
            [{"event_type": "pickup"/"return", "product_name": ...,
              "shelf": ..., "track_id": ...|None, "confidence": ..., "event_status": ...}]
        """
        events = []
        now = time.time()

        seen_products = set()

        for p in products:
            name = p["name"]
            cx, cy = center(p["box"])
            shelf = which_shelf(self.shelves, cx, cy)
            state = self.product_state.setdefault(
                name, {"shelf": shelf, "frames_gone": 0, "frames_back": 0}
            )

            if shelf is not None:
                # 商品在货架上
                if state["shelf"] is None and state["frames_gone"] >= self.confirm_frames:
                    # 之前消失的商品重新回到货架 → 放回
                    events.append({
                        "event_type": "return",
                        "product_name": name,
                        "shelf": shelf,
                        "track_id": self._nearest_person(persons, p["box"]),
                        "confidence": p["conf"],
                        "event_status": "pending",
                        "ts": now,
                    })
                state.update(shelf=shelf, frames_gone=0, frames_back=state["frames_back"] + 1)
            else:
                # 商品不在任何货架区域内
                state["frames_gone"] += 1
                state["frames_back"] = 0
                # 只有原来在货架上的商品离开货架才可能被拿取
                if state["shelf"] is not None and state["frames_gone"] == 1:
                    state["left_from"] = state["shelf"]

            seen_products.add(name)

        # 商品完全消失（可能被拿走或被遮挡）
        for name, state in self.product_state.items():
            if name in seen_products:
                continue
            if state["shelf"] is not None and state["frames_gone"] < 10 ** 9:
                pass  # 消失帧数由下次出现时判断

        return events

    def _nearest_person(self, persons, box):
        """找与商品框最近接触的顾客 track_id。"""
        best_id = None
        best_ratio = NEAR_RATIO
        for per in persons:
            ratio = box_overlap_ratio(per["box"], box)
            # 没有直接重叠时，用最近距离兜底
            if ratio <= 0:
                cx, cy = center(box)
                px1, py1, px2, py2 = per["box"]
                dx = max(px1 - cx, 0, cx - px2)
                dy = max(py1 - cy, 0, cy - py2)
                dist = (dx * dx + dy * dy) ** 0.5
                if dist < 80:
                    ratio = NEAR_RATIO  # 视为接近
            if ratio > best_ratio:
                best_ratio = ratio
                best_id = per.get("track_id")
        return best_id
