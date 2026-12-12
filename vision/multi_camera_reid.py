import os
import time
import argparse
from collections import deque

import cv2
import numpy as np
import torch
from ultralytics import YOLO
from torchreid.utils import FeatureExtractor

from detector import Detector
from behavior_analyzer import BehaviorAnalyzer
from event_client import post_event, post_identities, post_cameras


# =========================
# 路径配置（自动定位，换电脑不用改）
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

YOLO_MODEL = os.path.join(BASE_DIR, "models", "yolov8n.pt")

# 优先使用自定义的 botsort_custom.yaml，如果没有就退回默认的 botsort.yaml
_custom_tracker = os.path.join(BASE_DIR, "botsort_custom.yaml")
_default_tracker = os.path.join(BASE_DIR, "botsort.yaml")
TRACKER_PATH = _custom_tracker if os.path.isfile(_custom_tracker) else _default_tracker

REID_WEIGHTS = os.path.join(
    os.path.dirname(BASE_DIR),
    "reid_weights",
    "osnet_x1_0_msmt17_combineall_256x128_amsgrad_ep150_stp60_lr0.0015_"
    "b64_fb10_softmax_labelsmooth_flip_jitter.pth",
)


# =========================
# ReID 参数配置
# =========================
# 外观相似度阈值：需要根据真实摄像头画面调试
REID_THRESHOLD = 0.50

# 同屏保护：候选身份在「同一摄像头」最近该时长内出现过，视为仍在同屏，不允许合并
SAME_CAMERA_PROTECT = 0.5

# 用户轨迹多长时间未出现后，从匹配库中删除（秒）
IDENTITY_TTL = 60.0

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
        debug = []

        # 搜索可匹配的历史身份
        for candidate_id, identity in self.identities.items():
            gone = now - identity["camera_seen"].get(camera, -1e9)

            # 同屏保护：候选身份最近还在同一摄像头出现，说明是画面里的另一个人，跳过不合并
            if gone < SAME_CAMERA_PROTECT:
                debug.append(f"    {candidate_id}: 离开{gone:.1f}s < {SAME_CAMERA_PROTECT}s，跳过")
                continue

            # 其余情况（离开当前摄像头足够久，或出现在其他摄像头）都允许外观匹配
            # 取「最大相似度」：历史特征里只要有一个和当前接近，就认为是同一个人
            similarities = [
                float(np.dot(feature, old_feature))
                for old_feature in identity["features"]
            ]
            similarity = float(max(similarities)) if similarities else -1.0
            debug.append(f"    {candidate_id}: 离开{gone:.1f}s，相似度={similarity:.3f}")

            if similarity > best_similarity:
                best_similarity = similarity
                best_id = candidate_id

        print(f"[ReID] {camera} 新轨迹 local={local_id}")
        for line in debug:
            print(line)

        if best_id is not None and best_similarity >= REID_THRESHOLD:
            print(f"    => 匹配 {best_id}（{best_similarity:.3f} >= {REID_THRESHOLD}）")
            global_id = best_id
            identity = self.identities[global_id]

            identity["features"].append(feature)
            identity["last_seen"] = now
            identity["camera_seen"][camera] = now
        else:
            print(f"    => 新建身份（最佳 {best_similarity:.3f} < {REID_THRESHOLD}）")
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


def report_cameras(captures):
    """把各摄像头的打开状态上报到后端。"""
    post_cameras([
        {"camera_id": name, "status": "open" if cap.isOpened() else "failed"}
        for name, cap in captures.items()
    ])


def main():
    parser = argparse.ArgumentParser(
        description="YOLOv8 + OSNet 多摄像头行人重识别系统"
    )

    parser.add_argument(
        "--cameras",
        nargs="+",
        default=["0", "1", "2", "3", "4"],
        help="摄像头编号或视频文件路径，默认尝试 5 路摄像头 0-4"
    )

    parser.add_argument(
        "--model",
        default=YOLO_MODEL,
        help="行人检测模型路径（默认 yolov8n.pt，检测 person）"
    )

    parser.add_argument(
        "--product-model",
        default=None,
        help="商品检测模型路径（如 best.pt），默认同 --model"
    )

    parser.add_argument(
        "--tracker",
        default=TRACKER_PATH,
        help="BotSORT 跟踪器配置文件路径"
    )

    parser.add_argument(
        "--reid-weights",
        default=REID_WEIGHTS,
        help="OSNet 预训练权重文件路径"
    )

    parser.add_argument(
        "--conf",
        type=float,
        default=0.25,
        help="YOLO 检测置信度阈值"
    )

    parser.add_argument(
        "--imgsz",
        type=int,
        default=416,
        help="YOLO 推理尺寸"
    )

    parser.add_argument(
        "--product-conf",
        type=float,
        default=0.35,
        help="商品检测置信度阈值"
    )

    parser.add_argument(
        "--product-classes",
        nargs="*",
        type=int,
        default=None,
        help="商品类别 ID，微调模型时使用"
    )

    parser.add_argument(
        "--session",
        type=int,
        default=None,
        help="兜底会话 ID；未绑定到账号时事件归属该会话（可选）"
    )

    args = parser.parse_args()

    # =============== 文件存在性检查 ===============
    if not os.path.isfile(args.model):
        raise FileNotFoundError(f"找不到 YOLO 模型文件：{args.model}")

    if not os.path.isfile(args.tracker):
        raise FileNotFoundError(f"找不到跟踪器配置文件：{args.tracker}")

    if not os.path.isfile(args.reid_weights):
        raise FileNotFoundError(f"找不到 ReID 权重文件：{args.reid_weights}")

    # =============== 设备 ===============
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("=" * 60)
    print(f"当前设备：{device}")
    print(f"行人模型：{args.model}")
    print(f"商品模型：{args.product_model or args.model}")
    print(f"跟踪器  ：{args.tracker}")
    print(f"ReID 权重：{args.reid_weights}")
    print(f"摄像头  ：{args.cameras}")
    print("=" * 60)
    print("按 q 退出，按 p 暂停/继续")

    # =============== 加载模型 ===============
    # 每路摄像头有自己的 YOLO 模型与跟踪状态
    models = {
        camera_name: YOLO(args.model)
        for camera_name in args.cameras
    }

    # 加载 OSNet 外观特征提取器
    extractor = FeatureExtractor(
        model_name="osnet_x1_0",
        model_path=args.reid_weights,
        device=device
    )

    # 商品检测器与行为分析器（每路摄像头独立，货架配置在 BehaviorAnalyzer 内部加载）
    product_model = args.product_model or args.model
    detectors = {
        camera_name: Detector(
            model_path=product_model,
            product_conf=args.product_conf,
            product_classes=args.product_classes,
            person_classes=[],  # 商品模型没有 person 类别，禁用 person 检测，避免商品被误判成 person
        )
        for camera_name in args.cameras
    }

    analyzers = {
        camera_name: BehaviorAnalyzer()
        for camera_name in args.cameras
    }

    # =============== 打开视频源 ===============
    captures = {}
    for camera_name in args.cameras:
        # 数字 -> 摄像头索引；否则按视频文件路径处理
        source = int(camera_name) if camera_name.isdigit() else camera_name
        captures[camera_name] = cv2.VideoCapture(source)

        if not captures[camera_name].isOpened():
            print(
                f"警告：摄像头/视频 {camera_name} 打开失败，"
                "请检查设备编号和占用情况。"
            )

    # 启动时上报一次摄像头状态
    report_cameras(captures)

    manager = GlobalIdentityManager()

    # 用于暂停时显示上一帧
    last_annotated = {}
    paused = False

    # 身份上报节流
    last_report = 0.0

    try:
        while True:
            now = time.time()
            manager.cleanup(now)

            # 定期上报当前活跃身份与摄像头状态（供前端展示）
            if now - last_report > 2.0:
                last_report = now
                post_identities([
                    {"visual_global_id": gid, "camera_id": None}
                    for gid in manager.identities.keys()
                ])
                report_cameras(captures)

            opened_count = 0

            for camera_name, cap in captures.items():
                if not cap.isOpened():
                    continue

                opened_count += 1

                # ---------- 暂停 ----------
                if paused:
                    if camera_name in last_annotated:
                        cv2.imshow(
                            f"Camera_{camera_name}",
                            last_annotated[camera_name]
                        )
                    continue

                # ---------- 读取帧 ----------
                ok, frame = cap.read()

                if not ok:
                    continue

                # ---------- YOLO 检测 + BotSORT 跟踪 ----------
                result = models[camera_name].track(
                    frame,
                    persist=True,
                    classes=[0],
                    tracker=args.tracker,
                    conf=args.conf,
                    imgsz=args.imgsz,
                    verbose=False
                )[0]

                annotated = frame.copy()

                if result.boxes is None or result.boxes.id is None:
                    # 当前无检测，直接显示原始画面
                    cv2.putText(
                        annotated,
                        f"Camera {camera_name} | Persons: 0",
                        (20, 35),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 255),
                        2
                    )
                    last_annotated[camera_name] = annotated
                    cv2.imshow(f"Camera_{camera_name}", annotated)
                    continue

                boxes = result.boxes.xyxy.cpu().numpy()
                local_ids = result.boxes.id.int().cpu().tolist()

                # ---------- 裁剪行人图像，送入 ReID 特征提取器 ----------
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

                # ---------- ReID 特征提取 ----------
                persons = []   # 本帧行人：box + track_id + global_id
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

                        persons.append({
                            "box": [x1, y1, x2, y2],
                            "track_id": local_ids[detection_index],
                            "global_id": global_id,
                        })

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

                # ---------- 商品检测 + 行为分析 + 事件推送 ----------
                _, products = detectors[camera_name].detect(frame)

                # 过滤：商品框和行人框 IoU 过高，说明是把「人」误检成了商品
                filtered_products = []
                for p in products:
                    px1, py1, px2, py2 = p["box"]
                    overlap_person = False
                    for per in persons:
                        qx1, qy1, qx2, qy2 = per["box"]
                        ix1, iy1 = max(px1, qx1), max(py1, qy1)
                        ix2, iy2 = min(px2, qx2), min(py2, qy2)
                        if ix2 > ix1 and iy2 > iy1:
                            inter = (ix2 - ix1) * (iy2 - iy1)
                            area_p = max(1, (px2 - px1) * (py2 - py1))
                            area_q = max(1, (qx2 - qx1) * (qy2 - qy1))
                            iou = inter / (area_p + area_q - inter)
                            if iou > 0.5:
                                overlap_person = True
                                break
                    if not overlap_person:
                        filtered_products.append(p)
                products = filtered_products

                events = analyzers[camera_name].analyze(persons, products)

                # 画商品框，让画面能直观看到检测结果
                for p in products:
                    x1, y1, x2, y2 = p["box"]
                    label = "%s %.2f" % (p["name"], p["conf"])
                    cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 128, 255), 2)
                    cv2.putText(annotated, label, (x1, max(20, y1 - 6)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 128, 255), 2)

                # 局部 track_id → 全局号映射，用于事件归因
                id_to_global = {p["track_id"]: p["global_id"] for p in persons}

                for ev in events:
                    gid = id_to_global.get(ev.get("track_id"))
                    print(f"[行为事件] {ev['event_type']} track_id={ev.get('track_id')} gid={gid} persons={len(persons)}")
                    if gid is None:
                        continue   # 无法归因到具体用户，跳过（不推送）
                    post_event(
                        session_id=args.session,
                        camera_id=camera_name,
                        track_id=ev.get("track_id"),
                        product_name=ev["product_name"],
                        event_type=ev["event_type"],
                        confidence=ev["confidence"],
                        event_status=ev["event_status"],
                        visual_global_id=gid,
                    )

                # ---------- 画面上叠加摄像头信息 ----------
                cv2.putText(
                    annotated,
                    f"Camera {camera_name} | Persons: {len(boxes)}",
                    (20, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2
                )

                if paused:
                    cv2.putText(
                        annotated,
                        "PAUSED (press P to resume)",
                        (20, 70),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 0, 255),
                        2
                    )

                last_annotated[camera_name] = annotated
                cv2.imshow(f"Camera_{camera_name}", annotated)

            if opened_count == 0:
                print("没有可读取的摄像头画面。")
                break

            # ---------- 按键处理 ----------
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break
            elif key == ord("p"):
                paused = not paused
                print("已暂停" if paused else "已继续")

    finally:
        for cap in captures.values():
            cap.release()

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()