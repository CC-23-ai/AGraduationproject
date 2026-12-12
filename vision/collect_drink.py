# -*- coding: utf-8 -*-
"""用摄像头实时采集饮料训练图片。

用法：
    python collect_drink.py --out ../datasets/raw/drink2 --every 0.5

操作：
    拿着饮料在摄像头前慢慢移动/旋转/远近变化，脚本自动拍照。
    按 q 结束，照片保存到 --out 目录。
"""
import argparse
import os
import time

import cv2


def main():
    parser = argparse.ArgumentParser(description="摄像头采集饮料图片")
    parser.add_argument("--out", default="../datasets/raw/drink2", help="输出目录")
    parser.add_argument("--camera", type=int, default=0, help="摄像头编号")
    parser.add_argument("--every", type=float, default=0.5, help="每隔多少秒拍一张")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        print("无法打开摄像头", args.camera)
        return

    print("开始采集：拿着饮料多角度/远近展示，按 q 结束")
    idx = 0
    last = 0.0
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        cv2.imshow("collect", frame)

        now = time.time()
        if now - last >= args.every:
            path = os.path.join(args.out, "%05d.jpg" % idx)
            cv2.imwrite(path, frame)
            idx += 1
            last = now
            print("已采集 %d 张" % idx)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("共采集 %d 张，保存到 %s" % (idx, args.out))


if __name__ == "__main__":
    main()
