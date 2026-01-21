import os
from pathlib import Path
from dotenv import load_dotenv

# 项目根目录
BASE_DIR = Path(__file__).parent.parent
load_dotenv(BASE_DIR / ".env")

class Config:
    # 项目路径
    BASE_DIR = BASE_DIR
    DATA_DIR = BASE_DIR / "data"
    LOGS_DIR = BASE_DIR / "logs"
    
    # Cloudflare 中转邮箱域名
    CF_EMAIL_DOMAIN = os.getenv("CF_EMAIL_DOMAIN", "")
    
    # 163 邮箱配置
    MAIL_163_USER = os.getenv("MAIL_163_USER", "")
    MAIL_163_PASSWORD = os.getenv("MAIL_163_PASSWORD", "")
    MAIL_163_IMAP_SERVER = "imap.163.com"
    MAIL_163_IMAP_PORT = 993
    
    # Windsurf 注册配置
    WINDSURF_SIGNUP_URL = "https://windsurf.com/account/register"
    
    # 浏览器配置
    HEADLESS = False
    SLOW_MO = 100
    
    # API 配置
    API_HOST = os.getenv("API_HOST", "127.0.0.1")
    API_PORT = int(os.getenv("API_PORT", "8000"))
