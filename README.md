# 基于 Python 与机器视觉的无人超市智能结算系统

## 项目简介

通过摄像头采集视频，使用目标检测与多目标跟踪识别顾客与商品，结合货架区域分析商品拿取与放回行为，自动更新购物清单并支持订单结算。

## 目录结构

```
├── backend/          # Flask 后端
│   ├── app/
│   │   ├── models/   # 数据模型（商品、会话、事件、购物车、订单）
│   │   └── routes/   # API 路由
│   ├── sql/          # 数据库初始化脚本
│   └── run.py        # 启动入口
├── frontend/         # Vue 3 前端
│   └── src/
│       ├── api/      # 后端接口封装
│       ├── router/   # 路由
│       └── views/    # 页面
└── vision/           # 机器视觉模块
    ├── main.py              # 主入口
    ├── detector.py          # YOLO 目标检测
    ├── tracker.py           # BoT-SORT 多目标跟踪
    ├── behavior_analyzer.py # 拿取/放回行为分析
    ├── event_client.py      # 推送事件到后端
    ├── extract_frames.py    # 视频抽帧工具
    └── shelf_labeler.py     # 货架区域标定工具
```

## 环境要求

- Python 3.10+
- Node.js 18+
- MySQL 8.0

## 快速开始

### 1. 数据库

```bash
# MySQL 中创建数据库
python -c "import pymysql; c=pymysql.connect(host='127.0.0.1',user='root',password='your_password'); c.cursor().execute('CREATE DATABASE IF NOT EXISTS smart_supermarket CHARACTER SET utf8mb4'); c.close()"
```

### 2. 后端

```bash
cd backend
cp .env.example .env        # 编辑 .env 填写 MySQL 密码
pip install -r requirements.txt

# 建表
python -c "
import sys; sys.path.insert(0,'.')
import app.models.product, app.models.session, app.models.event, app.models.cart, app.models.order
from app import create_app, db
a = create_app()
with a.app_context(): db.create_all(); print('ok')
"

python run.py               # 启动，默认端口 5000
```

### 3. 前端

前端代码位于项目根目录下的 `frontend/` 目录（Vue 3 + Vite + Element Plus）。

- 页面入口：`frontend/index.html`（实际加载 `src/main.js`）
- 主要目录：`src/api/`（后端接口封装）、`src/router/`（路由）、`src/views/`（页面）、`src/utils/`（工具）
- 后端代理：`frontend/vite.config.js` 把 `/api` 转发到 `http://127.0.0.1:5000`

```bash
cd frontend
npm install
npm run dev                 # 启动，默认端口 5173，/api 自动代理到 5000
```

浏览器打开 http://localhost:5173

### 4. 视觉模块

```bash
cd vision

# 标定货架区域（鼠标拖拽画框，按 s 保存）
python shelf_labeler.py --video your_video.mp4

# 启动主流程（连接摄像头，推送事件到后端）
python main.py --source 0 --session 1
```

## 商品模型训练

```bash
# 1. 录制商品视频后抽帧
python vision/extract_frames.py --video coke.mp4 --out datasets/raw/coke --every 5

# 2. 在 Roboflow 标注并导出 YOLO 格式

# 3. 训练
yolo train data=datasets/data.yaml model=yolov8n.pt epochs=50 imgsz=640

# 4. 使用自定义模型
python vision/main.py --source 0 --model runs/detect/train/weights/best.pt --product-classes 0 1 2
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET  | /api/products/ | 商品列表 |
| POST | /api/products/ | 新增商品 |
| POST | /api/sessions/ | 创建顾客会话 |
| GET  | /api/sessions/{id}/cart | 查询购物清单 |
| POST | /api/cart/items | 加入购物车 |
| DELETE | /api/cart/items/{id} | 移除购物车商品 |
| POST | /api/vision/events | 视觉模块推送行为事件 |
| GET  | /api/vision/events | 查询行为事件 |
| POST | /api/vision/events/{id}/confirm | 确认或撤销事件 |
| POST | /api/orders/ | 生成订单 |
| GET  | /api/orders/{order_no} | 查询订单 |
