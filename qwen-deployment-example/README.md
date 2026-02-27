# Qwen 模型部署示例

这是一个用于部署通义千问（Qwen）最新模型的示例项目，包含前端界面可以切换不同的模型，并提供一键部署功能。

## 项目结构

```
qwen-deployment-example/
├── README.md
├── docker-compose.yml
├── frontend/
│   ├── package.json
│   ├── src/
│   │   ├── App.vue
│   │   └── main.js
│   └── vite.config.js
└── backend/
    ├── requirements.txt
    ├── app.py
    └── models.py
```

## 功能特性

- 支持多种Qwen模型（如Qwen-7B、Qwen-14B、Qwen-72B、Qwen3.5-Plus等）
- 支持DeepSeek最新模型（DeepSeek V2、DeepSeek V2.5）
- 前端界面可切换不同模型
- 一键部署
- RESTful API接口
- Docker容器化部署

## 部署方式

### 使用Docker Compose（推荐）

```bash
docker-compose up -d
```

### 手动部署

1. 启动后端服务：
```bash
cd backend
pip install -r requirements.txt
python app.py
```

2. 启动前端服务：
```bash
cd frontend
npm install
npm run dev
```