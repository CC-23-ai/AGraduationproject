@echo off
rem Full drink training: collect -> auto-label -> train -> copy best.pt

echo ============================================
echo  Step 1/3: Collect training images
echo  Hold the drink in front of camera, multi-angle.
echo  Press q in the video window to finish.
echo ============================================
D:\a\envs\yolov8\python.exe vision\collect_drink.py --out datasets\raw\drink2

echo.
echo ============================================
echo  Step 2/3: Auto-labeling (yolov8n detects bottle)
echo ============================================
D:\a\envs\yolov8\python.exe datasets\prepare_drink2.py

echo.
echo ============================================
echo  Step 3/3: Training (CPU, ~15-30 min)
echo ============================================
D:\a\envs\yolov8\python.exe datasets\train.py

echo.
echo Done! Model saved to vision\models\best.pt
pause
