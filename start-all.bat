@echo off
chcp 65001 >nul
rem 一键启动：后端 Flask(5000) + 前端 Vite(5173) + 视觉模块(摄像头)

start "后端5000【按q退出】" cmd /k "cd /d D:\AGraduationproject\backend && D:\python\python.exe run.py"

start "前端5173【按q退出】" cmd /k "cd /d D:\AGraduationproject\frontend && npm run dev"

start "摄像头【点画面窗口按q退出/p暂停】" cmd /k "cd /d D:\AGraduationproject\vision && D:\a\envs\yolov8\python.exe multi_camera_reid.py --cameras 0 1 2 3 4"

echo.
echo 三个窗口已启动（每个窗口标题栏都有按键提示）：
echo   后端   http://127.0.0.1:5000   在该窗口按 q 退出
echo   前端   http://localhost:5173    在该窗口按 q 退出
echo   摄像头  点摄像头画面窗口  按 q 退出 / p 暂停
echo.
