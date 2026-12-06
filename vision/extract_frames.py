# -*- coding: utf-8 -*-
"""从商品视频中每隔 N 帧抽取一张图片，用于构建标注数据集。

用法：
    python extract_frames.py --video coke.mp4 --out ../datasets/raw/coke --every 5
"""
import argparse
import os

import cv2


def main():
    parser = argparse.ArgumentParser(description="视频抽帧")
    parser.add_argument("--video", required=True, help="视频文件路径")
    parser.add_argument("--out", required=True, help="图片输出目录")
    parser.add_argument("--every", type=int, default=5, help="每隔多少帧取一张")
    parser.add_argument("--max", type=int, default=0, help="最多保存多少张，0 表示不限")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        print("无法打开视频：", args.video)
        return

    idx = 0
    saved = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        if idx % args.every == 0:
            path = os.path.join(args.out, "%05d.jpg" % saved)
            cv2.imwrite(path, frame)
            saved += 1

            if args.max and saved >= args.max:
                break

        idx += 1

    cap.release()
    print("共读取 %d 帧，保存 %d 张图片到 %s" % (idx, saved, args.out))


if __name__ == "__main__":
    main()
