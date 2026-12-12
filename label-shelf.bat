@echo off
rem Shelf labeling tool (uses camera 0)

start "shelf-labeler [drag box -> Enter -> s=save -> q=quit]" cmd /k "cd /d D:\AGraduationproject\vision && D:\a\envs\yolov8\python.exe shelf_labeler.py --camera 0"
