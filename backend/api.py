"""
FastAPI 服务 - 多工具自动注册 API
"""
from fastapi import FastAPI, BackgroundTasks, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import threading

from config import Config
from database import init_db, get_all_accounts, get_verified_accounts, save_account, update_account_status, get_tool_stats
from core.registry import PluginRegistry
from core.types import ToolType, AccountInfo
import plugins  # 触发插件注册

app = FastAPI(title="多工具自动注册 API", version="2.0.0")

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册任务状态
registration_status = {
    "running": False,
    "current": 0,
    "total": 0,
    "success": 0,
    "failed": 0,
    "logs": []
}

class RegisterRequest(BaseModel):
    tool: str = "windsurf"
    count: int = 1

class AccountResponse(BaseModel):
    id: int
    tool: str
    email: str
    password: str
    status: str
    created_at: str
    verified_at: Optional[str] = None

@app.on_event("startup")
async def startup():
    """启动时初始化数据库"""
    Config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    Config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    init_db()

@app.get("/")
async def root():
    return {"message": "多工具自动注册 API", "version": "2.0.0"}

@app.get("/api/tools")
async def list_tools():
    """获取支持的工具列表"""
    return {
        "tools": PluginRegistry.get_plugin_info(),
        "available": [t.value for t in PluginRegistry.list_plugins()]
    }

@app.get("/api/stats")
async def get_stats():
    """获取各工具统计信息"""
    return get_tool_stats()

@app.get("/api/accounts")
async def list_accounts(tool: Optional[str] = Query(None)):
    """获取所有账号"""
    accounts = get_all_accounts(tool)
    return {
        "total": len(accounts),
        "accounts": [
            {
                "id": a[0],
                "tool": a[1],
                "email": a[2],
                "password": a[3],
                "status": a[4],
                "created_at": a[5],
                "verified_at": a[6]
            }
            for a in accounts
        ]
    }

@app.get("/api/accounts/verified")
async def list_verified_accounts(tool: Optional[str] = Query(None)):
    """获取已验证账号"""
    accounts = get_verified_accounts(tool)
    return {
        "total": len(accounts),
        "accounts": [{"tool": a[0], "email": a[1], "password": a[2]} for a in accounts]
    }

@app.get("/api/status")
async def get_status():
    """获取注册任务状态"""
    return registration_status

@app.post("/api/register")
async def start_registration(request: RegisterRequest, background_tasks: BackgroundTasks):
    """开始注册任务"""
    if registration_status["running"]:
        raise HTTPException(status_code=400, detail="已有注册任务在运行")
    
    # 验证工具类型
    try:
        tool_type = ToolType(request.tool)
        PluginRegistry.get(tool_type)
    except (ValueError, KeyError):
        raise HTTPException(status_code=400, detail=f"不支持的工具类型: {request.tool}")
    
    background_tasks.add_task(run_registration, request.tool, request.count)
    return {"message": f"开始注册 {request.count} 个 {request.tool} 账号", "status": "started"}

@app.post("/api/register/stop")
async def stop_registration():
    """停止注册任务"""
    registration_status["running"] = False
    return {"message": "正在停止注册任务"}

def run_registration(tool: str, count: int):
    """后台运行注册任务"""
    global registration_status
    
    registration_status = {
        "running": True,
        "tool": tool,
        "current": 0,
        "total": count,
        "success": 0,
        "failed": 0,
        "logs": []
    }
    
    try:
        from services.email_generator import generate_email, generate_password, generate_name
        from services.mail_reader import MailReader
        
        tool_type = ToolType(tool)
        
        mail_reader = MailReader()
        mail_reader.connect()
        
        for i in range(count):
            if not registration_status["running"]:
                registration_status["logs"].append("任务已停止")
                break
            
            registration_status["current"] = i + 1
            registration_status["logs"].append(f"[{tool}] 开始第 {i+1}/{count} 次注册")
            
            try:
                email = generate_email()
                password = generate_password()
                first_name, last_name = generate_name()
                
                # 使用插件注册表创建注册实例
                registration = PluginRegistry.create(tool_type)
                account = AccountInfo(email=email, password=password, first_name=first_name, last_name=last_name)
                
                save_account(email, password, tool=tool)
                
                registration.start_browser()
                registration.navigate_to_signup()
                
                if registration.fill_registration_form(account):
                    if registration.handle_captcha():
                        verification = mail_reader.wait_for_verification_email(email, timeout=180)
                        if verification:
                            registration.input_verification_code(verification)
                            if registration.check_registration_success():
                                update_account_status(email, "verified", tool=tool)
                                registration_status["success"] += 1
                                registration_status["logs"].append(f"✅ [{tool}] {email} 注册成功")
                            else:
                                update_account_status(email, "unverified", tool=tool)
                                registration_status["failed"] += 1
                        else:
                            update_account_status(email, "no_email", tool=tool)
                            registration_status["failed"] += 1
                    else:
                        update_account_status(email, "turnstile_failed", tool=tool)
                        registration_status["failed"] += 1
                else:
                    update_account_status(email, "failed", tool=tool)
                    registration_status["failed"] += 1
                
                registration.close_browser()
                
            except Exception as e:
                registration_status["logs"].append(f"❌ [{tool}] 注册失败: {str(e)}")
                registration_status["failed"] += 1
        
        mail_reader.disconnect()
        
    except Exception as e:
        registration_status["logs"].append(f"❌ 任务异常: {str(e)}")
    
    registration_status["running"] = False
    registration_status["logs"].append(f"[{tool}] 注册完成: 成功 {registration_status['success']}/{count}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=Config.API_HOST, port=Config.API_PORT)
