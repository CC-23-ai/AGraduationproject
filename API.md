# 后端 API 接口文档

## 基本信息

- 服务地址：`http://127.0.0.1:5000`（后端 Flask，入口 `backend/run.py`）
- 前端开发时通过 Vite 代理访问：`/api` → `http://127.0.0.1:5000`（见 `frontend/vite.config.js`）
- 数据格式：请求与响应均为 `application/json`
- 认证方式：JWT（`Authorization: Bearer <token>`）

## 通用说明

### 认证

- 标注 `🔒` 的接口需要登录（`@jwt_required`），请求头带上：
  ```
  Authorization: Bearer <access_token>
  ```
- 标注 `🔐` 的接口仅管理员可用（`@admin_required`），即 `role=admin` 的 token。
- 前端已在请求拦截器中自动附加 token（`frontend/src/api/index.js`）。

### 错误响应格式

```json
{ "error": "错误描述" }
```

### 状态码

| 状态码 | 含义 |
|--------|------|
| 200 / 201 | 成功（201 表示创建成功） |
| 400 | 参数错误 / 业务校验失败 |
| 401 | 未登录或 token 无效 |
| 403 | 权限不足（非管理员） |
| 404 | 资源不存在 |

---

## 1. 认证 `/api/auth`

### 1.1 用户注册（自助） `POST /api/auth/signup`

无认证。限流：每分钟 5 次、每小时 20 次。

请求体：

```json
{ "username": "CC111", "password": "Cjz0623" }
```

响应 `201`：

```json
{ "id": 2, "username": "CC111", "role": "user", "created_at": "2026-12-12T00:00:00" }
```

错误 `400`：用户名已存在 / 用户名格式不符 / 密码过短。

### 1.2 登录 `POST /api/auth/login`

无认证。限流：每分钟 10 次、每小时 50 次。

请求体：

```json
{ "username": "admin", "password": "admin123" }
```

响应 `200`：

```json
{
  "access_token": "eyJhbGciOi...",
  "user": { "id": 1, "username": "admin", "role": "admin", "created_at": "..." }
}
```

错误 `401`：用户名或密码错误。

### 1.3 当前用户信息 🔒 `GET /api/auth/me`

响应 `200`：

```json
{ "id": 1, "username": "admin", "role": "admin", "created_at": "..." }
```

### 1.4 修改密码 🔒 `PUT /api/auth/password`

请求体：

```json
{ "old_password": "旧密码", "new_password": "新密码" }
```

响应 `200`：`{ "message": "密码修改成功" }`

错误 `400`：原密码错误 / 新密码过短。

### 1.5 用户列表 🔐 `GET /api/auth/users`

响应 `200`：用户数组。

### 1.6 管理员注册用户 🔐 `POST /api/auth/register`

请求体：

```json
{ "username": "zhangsan", "password": "123456", "role": "user" }
```

响应 `201`：用户对象。错误 `400`：用户名已存在。

---

## 2. 商品 `/api/products`

### 2.1 商品列表 `GET /api/products/`

返回所有 `status="active"` 的商品。

响应 `200`：

```json
[
  {
    "id": 1,
    "product_code": "P001",
    "name": "可乐",
    "category": "饮料",
    "price": 3.5,
    "image": null,
    "status": "active"
  }
]
```

### 2.2 商品详情 `GET /api/products/<product_id>`

响应 `200`：单个商品对象。

### 2.3 新增商品 🔐 `POST /api/products/`

请求体：

```json
{
  "product_code": "P002",
  "name": "牛奶",
  "category": "乳品",
  "price": 5.0,
  "image": null
}
```

响应 `201`：商品对象。

### 2.4 移除商品（下架）🔐 `DELETE /api/products/<product_id>`

软删除，商品 `status` 改为 `inactive`，不再出现在列表（保留订单/购物车关联）。

响应 `200`：`{ "message": "ok" }`

### 2.5 训练商品名 🔐 `GET/POST /api/products/train-name`

- `GET`：读取当前配置的训练商品名（下次训练会用这个名字）
- `POST`：设置训练商品名，保存到 `datasets/product_name.txt`，训练脚本据此自动生成 `data.yaml`

POST 请求体：

```json
{ "name": "可乐" }
```

响应 `200`：`{ "message": "ok", "name": "可乐" }`

### 2.6 已训练商品名 🔐 `GET /api/products/trained-name`

读取当前已训练好的模型（`vision/models/best.pt`）对应的商品名。

响应 `200`：

```json
{ "name": "统一柚见倾心" }
```

---

## 3. 会话 `/api/sessions`

### 3.1 创建会话 🔒 `POST /api/sessions/`

为当前登录用户创建一个新的顾客会话，并同时创建购物车。

响应 `201`：

```json
{
  "id": 1,
  "global_user_id": "User_1A2B3C4D",
  "user_id": 2,
  "start_time": "2026-12-12T00:00:00",
  "end_time": null,
  "status": "active"
}
```

### 3.2 我的当前会话 🔒 `GET /api/sessions/my`

返回当前用户最近的活跃会话（含购物车）。无会话时返回 `null`。

响应 `200`：

```json
{
  "id": 1,
  "global_user_id": "User_1A2B3C4D",
  "user_id": 2,
  "start_time": "...",
  "end_time": null,
  "status": "active",
  "cart_id": 1,
  "items": [
    { "id": 1, "product_id": 1, "product_name": "可乐", "quantity": 2, "unit_price": 3.5, "subtotal": 7.0 }
  ],
  "total": 7.0
}
```

### 3.3 我的订单 🔒 `GET /api/sessions/my/orders`

响应 `200`：订单数组（按创建时间倒序）。

### 3.4 会话详情 🔒 `GET /api/sessions/<session_id>`

响应 `200`：会话对象。

### 3.5 会话购物车 🔒 `GET /api/sessions/<session_id>/cart`

响应 `200`：

```json
{
  "cart_id": 1,
  "session_id": 1,
  "items": [ { "id": 1, "product_id": 1, "product_name": "可乐", "quantity": 1, "unit_price": 3.5, "subtotal": 3.5 } ],
  "total": 3.5
}
```

### 3.6 绑定视觉身份 🔒 `POST /api/sessions/<session_id>/bind`

把视觉 ReID 全局号（如 `User_001`）绑定到某个会话（账号）。**方案 B 的核心接口。**

请求体：

```json
{ "visual_global_id": "User_001" }
```

响应 `201`：

```json
{
  "id": 1,
  "visual_global_id": "User_001",
  "session_id": 1,
  "user_id": 2,
  "status": "active",
  "bound_at": "2026-12-12T00:00:00"
}
```

说明：一个全局号同一时刻只绑一个会话，重复绑定会自动释放旧绑定。

### 3.7 解绑视觉身份 🔒 `DELETE /api/sessions/<session_id>/bind`

响应 `200`：`{ "message": "ok" }`

### 3.8 列出活跃绑定 🔒 `GET /api/sessions/bindings`

响应 `200`：绑定对象数组（`IdentityBinding`）。

### 3.9 列出活跃会话 🔒 `GET /api/sessions/active`

列出所有 `status="active"` 的会话（含用户名），供身份绑定页面选择目标。

响应 `200`：会话数组，每项含 `id, global_user_id, user_id, username, start_time, end_time, status`。

---

## 4. 购物车 `/api/cart`

### 4.1 加入购物车 🔒 `POST /api/cart/items`

视觉模块确认「拿取」后调用；同商品重复加入则数量 +1。

请求体：

```json
{ "session_id": 1, "product_id": 1 }
```

响应 `201`：

```json
{ "id": 1, "product_id": 1, "product_name": "可乐", "quantity": 1, "unit_price": 3.5, "subtotal": 3.5 }
```

### 4.2 移除/减少商品 🔒 `DELETE /api/cart/items/<item_id>`

「放回」时调用；数量大于 1 则减 1，否则删除该条目。

响应 `200`：`{ "message": "ok" }`

---

## 5. 订单 `/api/orders`

### 5.1 生成订单 🔒 `POST /api/orders/`

根据购物车生成订单，金额由后端计算，购物车状态改为 `checked_out`。

请求体：

```json
{ "session_id": 1 }
```

响应 `201`：

```json
{
  "id": 1,
  "order_no": "202612120000001A2B3C",
  "session_id": 1,
  "total_amount": 7.0,
  "order_status": "pending",
  "created_at": "2026-12-12T00:00:00",
  "items": [
    { "product_id": 1, "product_name": "可乐", "quantity": 2, "unit_price": 3.5, "subtotal": 7.0 }
  ]
}
```

错误 `400`：购物车为空。

### 5.2 查询订单 🔒 `GET /api/orders/<order_no>`

响应 `200`：订单对象（含明细）。

---

## 6. 视觉事件 `/api/vision`

> 视觉模块（`vision/main.py`）通过 `event_client.py` 直接推送，无认证。

### 6.1 查询事件 `GET /api/vision/events`

查询参数：`session_id`（可选，按会话过滤）。默认返回最近 100 条。

响应 `200`：

```json
[
  {
    "id": 1,
    "session_id": 1,
    "camera_id": "cam0",
    "track_id": "1",
    "product_id": 1,
    "event_type": "pickup",
    "confidence": 0.92,
    "event_status": "pending",
    "created_at": "2026-12-12T00:00:00"
  }
]
```

### 6.2 推送事件 `POST /api/vision/events`

请求体：

```json
{
  "session_id": 1,
  "visual_global_id": "User_001",
  "camera_id": "cam0",
  "track_id": "1",
  "product_id": 1,
  "event_type": "pickup",
  "confidence": 0.92,
  "event_status": "pending"
}
```

- `event_type`：`pickup`（拿取）/ `return`（放回）
- `event_status`：`pending`（待确认）/ `confirmed`（直接确认，更新购物车）
- `confidence`、`event_status` 可省略，默认分别为 `0.0`、`pending`

会话归属（方案 B）：优先用 `visual_global_id` 查 `identity_bindings` 得到 `session_id`；未绑定或未提供时退回 `session_id`。两者都缺失则返回 `400`。

响应 `201`：事件对象。当 `event_status="confirmed"` 时，后端会同步更新购物车。

### 6.3 确认 / 撤销事件 `POST /api/vision/events/<event_id>/confirm`

请求体：

```json
{ "action": "confirm" }
```

- `action`：`confirm`（确认，更新购物车）/ `cancel`（撤销）

响应 `200`：更新后的事件对象。

### 6.4 上报活跃身份 `POST /api/vision/identities`

视觉进程周期性调用，上报当前画面里出现的全局身份（供前端绑定页面展示）。

请求体：

```json
{
  "identities": [
    { "visual_global_id": "User_001", "camera_id": "cam0" },
    { "visual_global_id": "User_002", "camera_id": "cam0" }
  ]
}
```

响应 `200`：`{ "message": "ok" }`

### 6.5 查询活跃身份 `GET /api/vision/identities`

返回最近 30 秒内上报过的全局身份。

响应 `200`：

```json
[
  { "id": 1, "visual_global_id": "User_001", "camera_id": "cam0", "last_seen": "..." }
]
```

### 6.6 上报摄像头状态 `POST /api/vision/cameras`

视觉进程上报各摄像头的打开状态。

请求体：

```json
{
  "cameras": [
    { "camera_id": "0", "status": "open" },
    { "camera_id": "1", "status": "failed" }
  ]
}
```

- `status`：`open`（打开成功）/ `failed`（打开失败）

响应 `200`：`{ "message": "ok" }`

### 6.7 查询摄像头状态 `GET /api/vision/cameras`

响应 `200`：

```json
[
  { "id": 1, "camera_id": "0", "status": "open", "last_seen": "..." }
]
```

---

## 7. 数据结构速查

| 对象 | 字段 |
|------|------|
| User | `id, username, role, created_at` |
| Product | `id, product_code, name, category, price, image, status` |
| Session | `id, global_user_id, user_id, start_time, end_time, status` |
| CartItem | `id, product_id, product_name, quantity, unit_price, subtotal` |
| Order | `id, order_no, session_id, total_amount, order_status, created_at, items[]` |
| OrderItem | `product_id, product_name, quantity, unit_price, subtotal` |
| BehaviorEvent | `id, session_id, camera_id, track_id, visual_global_id, product_id, event_type, confidence, event_status, created_at` |
| IdentityBinding | `id, visual_global_id, session_id, user_id, status, bound_at` |
| IdentityPresence | `id, visual_global_id, camera_id, last_seen` |
| CameraStatus | `id, camera_id, status, last_seen` |

> 金额字段（`price` / `unit_price` / `subtotal` / `total_amount`）在数据库中为 `DECIMAL(10,2)`，接口返回时转为数字（单位：元）。
