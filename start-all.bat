@echo off
rem 一键启动前后端：后端 Flask(5000) + 前端 Vite(5173)

start "backend-5000" cmd /k "cd /d D:\AGraduationproject\backend && D:\python\python.exe run.py"

start "frontend-5173" cmd /k "cd /d D:\AGraduationproject\frontend && npm run dev"

echo Backend (5000) and Frontend (5173) are starting in separate windows.
