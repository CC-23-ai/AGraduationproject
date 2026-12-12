@echo off
rem 一键启动：后端 Flask(5000) + 前端 Vite(5173) + 视觉模块(摄像头)

start "backend-5000" cmd /k "cd /d D:\AGraduationproject\backend && D:\python\python.exe run.py"

start "frontend-5173" cmd /k "cd /d D:\AGraduationproject\frontend && npm run dev"

start "vision-camera" cmd /k "cd /d D:\AGraduationproject\vision && D:\a\envs\yolov8\python.exe multi_camera_reid.py --cameras 0 1 2 3 4"

echo Backend (5000) / Frontend (5173) / Vision (camera) are starting in separate windows.
