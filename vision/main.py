# -*- coding: utf-8 -*-
"""视觉模块主入口。

用法：
    python main.py --source 0                        # 默认摄像头
    python main.py --source shop.mp4                 # 视频文件
    python main.py --source shop.mp4 --session 1     # 指定会话 ID
    python main.py --source shop.mp4 --model models/product.pt --product-classes 0 1 2

按键：
    q  退出
    p  暂停/继续
"""
import argparse
import os
import time

import cv2

from detector import Detector
from tracker import Tracker
from behavior_analyzer import BehaviorAnalyzer
from event_client import post_event


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def draw_persons(frame, tracks):
    for t in tracks:
        x1, y1, x2, y2 = t["box"]
        tid = t["track_id"]
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, "User_%03d" % tid, (x1, max(20, y1 - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2)


def draw_products(frame, products):
    for p in products:
        x1, y1, x2, y2 = p["box"]
        label = "%s %.2f" % (p["name"], p["conf"])
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 128, 255), 2)
        cv2.putText(frame, label, (x1, max(20, y1 - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 128, 255), 2)


def draw_shelves(frame, shelves):
    for name, coords in shelves.items():
        x1, y1, x2, y2 = coords
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 0), 1)
        cv2.putText(frame, name, (x1 + 4, y1 + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 2)


def draw_events(frame, events):
    for i, e in enumerate(events[-5:]):   # 最近 5 条
        text = "[%s] %s @ %s" % (e["event_type"], e["product_name"], e.get("shelf", ""))
        color = (0, 255, 255) if e["event_type"] == "pickup" else (255, 100, 0)
        cv2.putText(frame, text, (10, 30 + i * 24),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)


def main():
    parser = argparse.ArgumentParser(description="无人超市视觉模块")
    parser.add_argument("--source", default="0", help="摄像头编号或视频路径")
    parser.add_argument("--model", default=None, help="YOLO 权重路径")
    parser.add_argument("--product-classes", nargs="*", type=int, default=None,
                        help="商品类别 ID，微调模型时使用")
    parser.add_argument("--session", type=int, default=1, help="顾客会话 ID")
    parser.add_argument("--camera", default="cam0", help="摄像头标识")
    parser.add_argument("--conf-person", type=float, default=0.25)
    parser.add_argument("--conf-product", type=float, default=0.35)
    parser.add_argument("--imgsz", type=int, default=640)
    args = parser.parse_args()

    # 初始化模块
    tracker  = Tracker(model_path=args.model, conf=args.conf_person)
    detector = Detector(
        model_path=args.model,
        person_conf=args.conf_person,
        product_conf=args.conf_product,
        product_classes=args.product_classes,
    )
    analyzer = BehaviorAnalyzer()

    # 打开视频源
    source = int(args.source) if args.source.isdigit() else args.source
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print("无法打开视频源：", args.source)
        return

    print("=" * 50)
    print("视频源  ：", args.source)
    print("会话 ID ：", args.session)
    print("货架数量：", len(analyzer.shelves))
    print("按 q 退出，按 p 暂停/继续")
    print("=" * 50)

    paused = False
    recent_events = []
    last_frame = None

    try:
        while True:
            if not paused:
                ok, frame = cap.read()
                if not ok:
                    print("视频结束或读取失败")
                    break
                last_frame = frame.copy()

                # 1. 行人跟踪
                person_tracks = tracker.update(frame, classes=[0])
                # 给 person 加 track_id 字段供行为分析使用
                for t in person_tracks:
                    t["track_id"] = t["track_id"]

                # 2. 商品检测
                _, products = detector.detect(frame)

                # 3. 行为分析
                events = analyzer.analyze(person_tracks, products)

                # 4. 推送事件到后端
                for ev in events:
                    recent_events.append(ev)
                    post_event(
                        session_id=args.session,
                        camera_id=args.camera,
                        track_id=ev.get("track_id"),
                        product_name=ev["product_name"],
                        event_type=ev["event_type"],
                        confidence=ev["confidence"],
                        event_status=ev["event_status"],
                    )

                # 5. 绘制
                draw_shelves(frame, analyzer.shelves)
                draw_persons(frame, person_tracks)
                draw_products(frame, products)
                draw_events(frame, recent_events)

                cv2.putText(frame,
                            "Session:%d  Persons:%d  Products:%d" % (
                                args.session, len(person_tracks), len(products)),
                            (10, frame.shape[0] - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

            else:
                frame = last_frame.copy() if last_frame is not None else None
                if frame is not None:
                    cv2.putText(frame, "PAUSED", (10, 60),
                                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)

            if frame is not None:
                cv2.imshow("Smart Supermarket Vision", frame)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("p"):
                paused = not paused
                print("已暂停" if paused else "已继续")

    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("视觉模块已退出，共产生事件 %d 条" % len(recent_events))


if __name__ == "__main__":
    main()
