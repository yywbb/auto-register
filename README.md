# Windsurf 自动注册工具

基于 Python + DrissionPage + FastAPI 的 Windsurf 自动注册工具。

## 功能

- 自动生成随机邮箱（通过 Cloudflare Email Routing 中转）
- 自动填写注册表单
- 自动绕过 Cloudflare Turnstile 人机验证
- 自动从 163 邮箱获取验证码
- 支持批量注册
- 提供 RESTful API 接口
- Web 前端管理界面

## 项目结构

```
browser/
├── backend/           # 后端代码
│   ├── api.py         # FastAPI 服务
│   ├── browser_automation_dp.py  # 浏览器自动化
│   ├── config.py      # 配置管理
│   ├── database.py    # 数据库操作
│   ├── email_generator.py  # 邮箱生成
│   ├── mail_reader.py # 邮件读取
│   └── main.py        # CLI 入口
├── frontend/          # 前端代码 (Next.js)
├── data/              # 数据文件
│   └── accounts.db    # SQLite 数据库
├── logs/              # 日志文件
├── .env               # 环境变量
├── .env.example       # 环境变量示例
└── requirements.txt   # Python 依赖
```

## 前置条件

### 1. Cloudflare Email Routing 配置

1. 在 Cloudflare 添加你的域名
2. 进入 **Email** > **Email Routing**
3. 启用 Email Routing
4. 添加 **Catch-all** 规则，将所有邮件转发到你的 163 邮箱

### 2. 163 邮箱配置

1. 登录 163 邮箱
2. 进入 **设置** > **POP3/SMTP/IMAP**
3. 开启 **POP3 服务**
4. 获取 **授权码**（不是登录密码）

## 安装

```bash
# 创建虚拟环境
conda create -n windsurf python=3.11
conda activate windsurf

# 安装依赖
pip install -r requirements.txt
```

## 配置

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
CF_EMAIL_DOMAIN=your-domain.com
MAIL_163_USER=your_email@163.com
MAIL_163_PASSWORD=your_authorization_code
```

## 使用

### 方式一：命令行

```bash
cd backend

# 单次注册
python main.py

# 批量注册（例如注册 5 个账号）
python main.py -n 5

# 查看已注册账号
python main.py -l
```

### 方式二：API 服务

```bash
cd backend

# 启动 API 服务
python api.py

# 或使用 uvicorn
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

API 文档：http://localhost:8000/docs

### 方式三：Web 前端

```bash
cd frontend
pnpm install
pnpm dev
```

访问：http://localhost:3000

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/accounts` | 获取所有账号 |
| GET | `/api/accounts/verified` | 获取已验证账号 |
| GET | `/api/status` | 获取注册任务状态 |
| POST | `/api/register` | 开始注册任务 |
| POST | `/api/register/stop` | 停止注册任务 |

## 注意事项

1. 请合理使用，避免滥用
2. 使用 DrissionPage 可自动绕过 Turnstile 验证
3. 需要保持浏览器窗口可见（非 Headless 模式）
