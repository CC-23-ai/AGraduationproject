
import time
import argparse
from collections import deque

import cv2
import numpy as np
import torch
from ultralytics import YOLO
from torchreid.utils import FeatureExtractor


# =========================
# 参数配置
# =========================
YOLO_MODEL = r"D:\AGraduationproject\vision\models\yolov8n.pt"
TRACKER = "botsort.yaml"

# 外观相似度阈值：需要根据真实摄像头画面调试
REID_THRESHOLD = 0.75

# 只有在另一台摄像头近期也看到该用户时，
# 才优先考虑跨摄像头合并
CROSS_CAMERA_WINDOW = 2.0

# 用户轨迹多长时间未出现后，从匹配库中删除（秒）
IDENTITY_TTL = 30.0

# 每个用户保留最近若干个外观特征
MAX_FEATURES = 10


def normalize(feature):
    """将特征向量归一化。"""
    feature = np.asarray(feature, dtype=np.float32).reshape(-1)
    norm = np.linalg.norm(feature)

    if norm < 1e-12:
        return None

    return feature / norm


class GlobalIdentityManager:
    """把不同摄像头的局部轨迹映射到统一用户编号。"""

    def __init__(self):
        self.next_id = 1

        # global_id -> identity information
        self.identities = {}

        # (camera_name, local_track_id) -> global_id
        self.local_to_global = {}

    def new_identity(self, feature, camera, now):
        global_id = f"User_{self.next_id:03d}"
        self.next_id += 1

        self.identities[global_id] = {
            "features": deque([feature], maxlen=MAX_FEATURES),
            "last_seen": now,
            "camera_seen": {camera: now},
        }

        return global_id

    def update(self, camera, local_id, feature, now):
        key = (camera, int(local_id))

        # 已建立映射的局部轨迹，优先保持原有用户编号
        global_id = self.local_to_global.get(key)

        if global_id in self.identities:
            identity = self.identities[global_id]
            identity["last_seen"] = now
            identity["camera_seen"][camera] = now
            identity["features"].append(feature)
            return global_id

        best_id = None
        best_similarity = -1.0

        # 搜索近期在其他摄像头出现过的身份
        for candidate_id, identity in self.identities.items():

            # 不能把同一摄像头中的两个不同轨迹
            # 直接合并成同一个用户
            same_camera_recent = (
                now - identity["camera_seen"].get(camera, -1e9)
                < CROSS_CAMERA_WINDOW
            )

            if same_camera_recent:
                continue

            # 重叠视野场景：优先匹配近期在其他摄像头出现的用户
            other_camera_recent = any(
                cam != camera
                and now - seen_time < CROSS_CAMERA_WINDOW
                for cam, seen_time in identity["camera_seen"].items()
            )

            if not other_camera_recent:
                continue

            # 对历史外观特征取平均相似度，降低单帧噪声
            similarities = [
                float(np.dot(feature, old_feature))
                for old_feature in identity["features"]
            ]

            similarity = float(np.mean(similarities))

            if similarity > best_similarity:
                best_similarity = similarity
                best_id = candidate_id

        if best_id is not None and best_similarity >= REID_THRESHOLD:
            global_id = best_id
            identity = self.identities[global_id]

            identity["features"].append(feature)
            identity["last_seen"] = now
            identity["camera_seen"][camera] = now
        else:
            global_id = self.new_identity(feature, camera, now)

        self.local_to_global[key] = global_id
        return global_id

    def cleanup(self, now):
        """清理长时间没有出现的身份和过期轨迹映射。"""
        expired = [
            global_id
            for global_id, identity in self.identities.items()
            if now - identity["last_seen"] > IDENTITY_TTL
        ]

        for global_id in expired:
            del self.identities[global_id]

        expired_keys = [
            key
            for key, global_id in self.local_to_global.items()
            if global_id not in self.identities
        ]

        for key in expired_keys:
            del self.local_to_global[key]


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--cameras",
        nargs="+",
        default=["0"],
        help="摄像头编号，例如 --cameras 0 1 2"
    )

    parser.add_argument(
        "--reid-weights",
        required=True,
        help="OSNet 预训练权重文件路径"
    )

    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("当前设备：", device)

    # 加载 YOLO 检测模型
    models = {
        camera_name: YOLO(YOLO_MODEL)
        for camera_name in args.cameras
    }

    # 加载 OSNet 外观特征提取器
    extractor = FeatureExtractor(
        model_name="osnet_x1_0",
        model_path=args.reid_weights,
        device=device
    )

    captures = {}

    for camera_name in args.cameras:
        # 这里的名称是设备编号，如 0、1、2
        captures[camera_name] = cv2.VideoCapture(
            int(camera_name)
        )

        if not captures[camera_name].isOpened():
            print(
                f"警告：摄像头 {camera_name} 打开失败，"
                "请检查设备编号和占用情况。"
            )

    manager = GlobalIdentityManager()

    try:
        while True:
            now = time.time()
            manager.cleanup(now)

            opened_count = 0

            for camera_name, cap in captures.items():
                if not cap.isOpened():
                    continue

                ok, frame = cap.read()

                if not ok:
                    continue

                opened_count += 1

                # 每路摄像头有自己的 YOLO 模型与跟踪状态
                result = models[camera_name].track(
                    frame,
                    persist=True,
                    classes=[0],
                    tracker=TRACKER,
                    conf=0.25,
                    imgsz=416,
                    verbose=False
                )[0]

                annotated = frame.copy()

                if result.boxes is None or result.boxes.id is None:
                    cv2.imshow(
                        f"Camera_{camera_name}", annotated
                    )
                    continue

                boxes = result.boxes.xyxy.cpu().numpy()
                local_ids = result.boxes.id.int().cpu().tolist()

                # 裁剪行人图像，送入 ReID 特征提取器
                crops = []
                valid_indices = []

                height, width = frame.shape[:2]

                for i, box in enumerate(boxes):
                    x1, y1, x2, y2 = map(int, box)

                    x1 = max(0, min(x1, width - 1))
                    x2 = max(0, min(x2, width))
                    y1 = max(0, min(y1, height - 1))
                    y2 = max(0, min(y2, height))

                    if x2 <= x1 or y2 <= y1:
                        continue

                    crop = frame[y1:y2, x1:x2]

                    if crop.size == 0:
                        continue

                    # Torchreid 的 FeatureExtractor 接受图像列表
                    crops.append(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB))
                    valid_indices.append(i)

                if crops:
                    with torch.no_grad():
                        features = extractor(crops)

                    features = features.detach().cpu().numpy()

                    for feature_index, detection_index in enumerate(
                        valid_indices
                    ):
                        feature = normalize(features[feature_index])

                        if feature is None:
                            continue

                        global_id = manager.update(
                            camera=camera_name,
                            local_id=local_ids[detection_index],
                            feature=feature,
                            now=now
                        )

                        x1, y1, x2, y2 = map(
                            int, boxes[detection_index]
                        )

                        cv2.rectangle(
                            annotated,
                            (x1, y1),
                            (x2, y2),
                            (0, 255, 0),
                            2
                        )

                        label = (
                            f"{global_id} "
                            f"(local:{local_ids[detection_index]})"
                        )

                        cv2.putText(
                            annotated,
                            label,
                            (x1, max(25, y1 - 8)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0, 255, 0),
                            2
                        )

                cv2.putText(
                    annotated,
                    f"Camera {camera_name}",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 255),
                    2
                )

                cv2.imshow(
                    f"Camera_{camera_name}", annotated
                )

            if opened_count == 0:
                print("没有可读取的摄像头画面。")
                break

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        for cap in captures.values():
            cap.release()

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
