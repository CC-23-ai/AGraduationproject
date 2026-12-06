
import argparse
import os

import cv2
from ultralytics import YOLO


# 当前脚本所在目录：D:\AGraduationproject\vision
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 模型和跟踪器配置文件的绝对路径
MODEL_PATH = os.path.join(BASE_DIR, "models", "yolov8n.pt")
TRACKER_PATH = os.path.join(BASE_DIR, "botsort_custom.yaml")


def main():
    parser = argparse.ArgumentParser(
        description="YOLOv8 行人多目标跟踪"
    )

    parser.add_argument(
        "--source",
        default="0",
        help="视频来源：0 表示默认摄像头，也可以填写 MP4 路径"
    )

    parser.add_argument(
        "--tracker",
        default=TRACKER_PATH,
        help="跟踪器配置文件路径"
    )

    parser.add_argument(
        "--model",
        default=MODEL_PATH,
        help="YOLO 模型路径"
    )

    args = parser.parse_args()

    # 检查模型文件
    if not os.path.isfile(args.model):
        raise FileNotFoundError(
            f"找不到 YOLO 模型文件：{args.model}"
        )

    # 检查跟踪器配置文件
    if not os.path.isfile(args.tracker):
        raise FileNotFoundError(
            f"找不到跟踪器配置文件：{args.tracker}"
        )

    # 加载 YOLO 模型
    model = YOLO(args.model)

    # 打开摄像头或视频文件
    source = 0 if args.source == "0" else args.source
    cap = cv2.VideoCapture(source)

    if not cap.isOpened():
        print("无法打开摄像头或视频文件：", args.source)
        return

    print("YOLO 模型：", args.model)
    print("跟踪器：", args.tracker)
    print("视频来源：", args.source)
    print("按 q 退出，按 p 暂停/继续")

    paused = False

    try:
        while True:
            if not paused:
                success, frame = cap.read()

                if not success:
                    print("视频读取结束或读取失败")
                    break

                # 只检测行人，COCO 类别 ID 为 0
                results = model.track(
                    frame,
                    persist=True,
                    classes=[0],
                    tracker=args.tracker,
                    conf=0.25,
                    verbose=False
                )

                result = results[0]

                # 绘制检测框、类别和跟踪 ID
                annotated_frame = result.plot()

                # 当前检测框数量
                person_count = (
                    len(result.boxes)
                    if result.boxes is not None
                    else 0
                )

                cv2.putText(
                    annotated_frame,
                    f"Persons: {person_count}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                cv2.imshow(
                    "YOLOv8 Person Tracking",
                    annotated_frame
                )

            key = cv2.waitKey(30) & 0xFF

            if key == ord("q"):
                break
            elif key == ord("p"):
                paused = not paused

    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
