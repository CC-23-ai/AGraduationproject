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

> 💡 **一键启动（推荐）**：项目根目录有三个双击即用的启动器：
> - `start-all（一键启动）.bat`：启动 后端 + 前端 + 视觉模块
> - `train-drink（商品训练）.bat`：训练商品模型
> - `label-shelf（货架标定）.bat`：标定货架区域
>
> 下面「1~4」是手动启动的详细步骤（首次配置环境时需要，之后用启动器即可）。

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

- 货架标定：双击 `label-shelf（货架标定）.bat`（用摄像头实时画面标定，拖框 → 回车 → s 保存）
- 一键启动：双击 `start-all（一键启动）.bat`（后端 + 前端 + 视觉一起启动）

或手动运行：

```bash
cd vision

# 标定货架区域（--camera 0 用摄像头实时画面，标定和检测必须同一场景）
python shelf_labeler.py --camera 0

# 启动视觉模块（行人用 yolov8n.pt，商品用训练好的 best.pt）
python multi_camera_reid.py --product-model models/best.pt --product-classes 0 --cameras 0
```

## 商品模型训练

### 一键训练（推荐）

1. 前端「商品管理」页顶部，输入**训练商品名**（如「可乐」），点保存
2. 双击根目录的 `train-drink（商品训练）.bat`，自动完成：摄像头采集 → 自动预标注 → 训练 → 复制权重

### 训练前照片位置

| 位置 | 说明 |
|------|------|
| `datasets/raw/drink2/` | 摄像头采集的原始训练照片 |

### 训练完的位置

| 位置 | 说明 |
|------|------|
| `runs/detect/<商品名>/weights/best.pt` | 训练原始输出，目录名自动用商品名 |
| `vision/models/best.pt` | 脚本自动复制到这里，**视觉模块实际使用这个文件** |

### 训练商品名怎么改

在**前端「商品管理」页顶部**输入商品名并保存（无需改代码文件）。保存后：

- 自动生成 `datasets/data.yaml` 的 `names`（检测出的类别名）
- 训练输出目录自动用商品名（如 `runs/detect/可乐/`）

⚠️ 商品名必须和后端「商品管理」里添加的商品 `name` 完全一致，否则检测出来对不上、计不了费。

### 训练一个新商品的步骤

1. 前端「商品管理」→ 顶部输入训练商品名（如「可乐」）→ 保存
2. 前端「商品管理」→「新增商品」，`name` 填「可乐」、价格填好
3. 双击 `train-drink（商品训练）.bat`，摄像头采集商品 → 自动训练
4. 训练完用 `--product-model models/best.pt --product-classes 0` 跑视觉检测

## API 接口

> 完整接口文档见 [API.md](./API.md)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET  | /api/products/ | 商品列表 |
| POST | /api/products/ | 新增商品 |
| DELETE | /api/products/{id} | 移除商品（下架） |
| GET/POST | /api/products/train-name | 训练商品名（配置/读取） |
| GET  | /api/products/trained-name | 已训练商品名 |
| POST | /api/sessions/ | 创建顾客会话 |
| GET  | /api/sessions/{id}/cart | 查询购物清单 |
| POST | /api/sessions/{id}/bind | 绑定视觉身份 |
| GET  | /api/sessions/bindings | 活跃绑定列表 |
| POST | /api/cart/items | 加入购物车 |
| DELETE | /api/cart/items/{id} | 移除购物车商品 |
| POST | /api/vision/events | 视觉模块推送行为事件 |
| GET  | /api/vision/events | 查询行为事件 |
| POST | /api/vision/events/{id}/confirm | 确认或撤销事件 |
| GET  | /api/vision/identities | 当前活跃身份 |
| GET  | /api/vision/cameras | 摄像头状态 |
| POST | /api/orders/ | 生成订单 |
| GET  | /api/orders/{order_no} | 查询订单 |
