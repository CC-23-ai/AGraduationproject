@echo off
rem One-click startup: backend Flask(5000) + frontend Vite(5173) + vision(camera)

start "backend-5000 [Ctrl+C=quit]" cmd /k "cd /d D:\AGraduationproject\backend && D:\python\python.exe run.py"

start "frontend-5173 [q=quit]" cmd /k "cd /d D:\AGraduationproject\frontend && npm run dev"

start "camera [click video window: q=quit / p=pause]" cmd /k "cd /d D:\AGraduationproject\vision && D:\a\envs\yolov8\python.exe multi_camera_reid.py --cameras 0 1 2 3 4"

echo.
echo Three windows started (see each window title for keys):
echo   backend   http://127.0.0.1:5000   Ctrl+C = quit
echo   frontend  http://localhost:5173    q = quit
echo   camera    click the video window   q = quit / p = pause
echo.
