# -*- coding: utf-8 -*-
"""交互式货架区域标定工具。

用法：
    python shelf_labeler.py --video ../data/shop.mp4
    python shelf_labeler.py --image ../data/frame.jpg

操作说明：
    - 鼠标左键拖拽：绘制货架矩形区域
    - 输入货架名称后按回车确认
    - 按 s 保存配置到 shelf_config.json
    - 按 r 重置当前区域
    - 按 q 退出
"""
import argparse
import json
import os

import cv2


SAVE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shelf_config.json")

drawing = False
start_x = start_y = 0
end_x = end_y = 0
shelves = {}
current_frame = None


def mouse_callback(event, x, y, flags, param):
    global drawing, start_x, start_y, end_x, end_y, current_frame

    if event == cv2.EVENT_LBUTTONDOWN:
        drawing = True
        start_x, start_y = x, y

    elif event == cv2.EVENT_MOUSEMOVE and drawing:
        end_x, end_y = x, y

    elif event == cv2.EVENT_LBUTTONUP:
        drawing = False
        end_x, end_y = x, y


def main():
    global current_frame, shelves, drawing, start_x, start_y, end_x, end_y

    parser = argparse.ArgumentParser(description="货架区域标定工具")
    parser.add_argument("--video", default="", help="视频文件路径")
    parser.add_argument("--image", default="", help="图片文件路径")
    parser.add_argument("--camera", type=int, default=None, help="摄像头编号，用实时画面标定")
    args = parser.parse_args()

    # 加载已有配置
    if os.path.isfile(SAVE_PATH):
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            shelves = json.load(f)
        print("已加载现有货架配置：", list(shelves.keys()))

    # 读取第一帧作为背景
    if args.video:
        cap = cv2.VideoCapture(args.video)
        ok, frame = cap.read()
        cap.release()
        if not ok:
            print("无法读取视频")
            return
    elif args.image:
        frame = cv2.imread(args.image)
        if frame is None:
            print("无法读取图片")
            return
    elif args.camera is not None:
        cap = cv2.VideoCapture(args.camera)
        ok, frame = cap.read()
        cap.release()
        if not ok:
            print("无法打开摄像头：", args.camera)
            return
    else:
        print("请通过 --video、--image 或 --camera 指定背景图")
        return

    current_frame = frame.copy()

    cv2.namedWindow("shelf_labeler")
    cv2.setMouseCallback("shelf_labeler", mouse_callback)

    print("\n操作说明：")
    print("  拖拽鼠标：绘制矩形区域")
    print("  回车(Enter)：确认当前矩形（自动命名为 货架1/货架2...）")
    print("  s：保存配置到 shelf_config.json")
    print("  r：撤销最后一个区域")
    print("  q：退出\n")

    while True:
        display = current_frame.copy()

        # 绘制已保存的货架区域
        for name, coords in shelves.items():
            x1, y1, x2, y2 = coords
            cv2.rectangle(display, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(display, name, (x1 + 4, y1 + 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        # 绘制正在拖拽的矩形
        if drawing or (end_x and end_y):
            cv2.rectangle(display, (start_x, start_y), (end_x, end_y), (0, 0, 255), 2)

        cv2.imshow("shelf_labeler", display)
        key = cv2.waitKey(30) & 0xFF

        if key == ord("q"):
            break

        elif key == ord("s"):
            # 保存配置
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump(shelves, f, ensure_ascii=False, indent=2)
            print("配置已保存到", SAVE_PATH)

        elif key == ord("r"):
            # 撤销最后一个
            if shelves:
                last = list(shelves.keys())[-1]
                del shelves[last]
                print("已删除：", last)

        elif key == 13:  # 回车：确认当前矩形（自动命名为 货架1/货架2...）
            if end_x and end_y and abs(end_x - start_x) > 10:
                name = "货架%d" % (len(shelves) + 1)
                shelves[name] = [
                    min(start_x, end_x),
                    min(start_y, end_y),
                    max(start_x, end_x),
                    max(start_y, end_y),
                ]
                print("已添加：%s -> %s" % (name, shelves[name]))
                end_x = end_y = 0

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
