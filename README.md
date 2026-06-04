# 学生选课管理系统

一个完整的前后端分离项目，涵盖学生选课、退课、成绩录入、成绩单生成等功能。

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11 + FastAPI + SQLAlchemy + MySQL + JWT |
| 前端 | Vue 3 + Vite + Element Plus + Pinia + Vue Router |
| 数据库 | MySQL 8 |

---

## 功能模块

### 学生端
- 注册/登录
- 浏览可选课程（容量、时间冲突检测）
- 一键选课（满员不可选、已选不可重复选、时间冲突拦截）
- 我的课程：查看已选课程、退课
- 成绩查询：查看各课程成绩明细
- 成绩单：总学分、平均绩点、课程列表

### 教师端
- 查看自己所授课程
- 查看选课学生名单
- 录入成绩（平时、期中、期末），自动计算总评和绩点

### 管理后台
- 数据看板：学生数、教师数、课程数、选课数、今日选课统计
- 用户管理：按角色筛选查看
- 课程管理：增删改查、设置教师、容量、上课时间

---

## 项目结构

```
zw-005/
├── backend/                     # FastAPI 后端
│   ├── requirements.txt
│   ├── sql/
│   │   └── init.sql             # 数据库初始化脚本
│   └── app/
│       ├── main.py              # 应用入口
│       ├── core/                # 配置、数据库、安全
│       ├── dependencies.py      # JWT 鉴权依赖
│       ├── models.py            # SQLAlchemy 模型
│       ├── schemas.py           # Pydantic 校验模型
│       └── routers/             # API 路由
│
├── frontend/                    # Vue 3 前端
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.js
│       ├── App.vue
│       ├── router/
│       ├── api/                 # Axios 封装
│       ├── stores/              # Pinia 状态
│       └── views/
│           ├── Login.vue
│           ├── Register.vue
│           ├── student/         # 学生端
│           ├── teacher/         # 教师端
│           └── admin/           # 管理后台
│
└── README.md
```

---

## 快速启动

### 1. 数据库

```bash
mysql -u root -p < backend/sql/init.sql
```

默认创建了：
- 数据库 `course_db`
- 管理员：`admin` / `admin`
- 教师：`teacher1` / `admin`，`teacher2` / `admin`
- 学生：`student1` / `admin`，`student2` / `admin`
- 6 门示例课程

### 2. 后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

后端运行在 `http://localhost:8000`，自动文档：`/docs`

**修改 `app/core/config.py` 中的数据库密码为你本地的 root 密码。**

### 3. 前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 `http://localhost:3000`

---

## 访问入口

| 入口 | 路径 | 账号 |
|------|------|------|
| 学生端 | `/login` → `/student` | student1 / admin |
| 教师端 | `/login` → `/teacher` | teacher1 / admin |
| 管理后台 | `/login` → `/admin` | admin / admin |

---

## 核心设计

- **JWT 鉴权**：登录返回 Token，后续请求通过 `Authorization: Bearer <token>` 携带
- **角色权限控制**：`student` / `teacher` / `admin` 三角色，API 层通过依赖校验
- **选课冲突检测**：
  - 容量检查：满员后不可选
  - 重复选课检查：同一课程不可重复选
  - 时间冲突检查：同一时间段不可选多门课
- **成绩计算**：总评 = (平时 + 期中 + 期末) / 有效科目数，绩点 = 总评/10 - 5（最低0）
