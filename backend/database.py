import sqlite3
from datetime import datetime
from pathlib import Path
from loguru import logger
from config import Config

DB_PATH = Config.DATA_DIR / "accounts.db"

def init_db():
    """初始化数据库"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            verified_at TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()
    logger.info(f"数据库初始化完成: {DB_PATH}")

def save_account(email: str, password: str, status: str = "pending") -> int:
    """保存账号信息"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO accounts (email, password, status) VALUES (?, ?, ?)",
        (email, password, status)
    )
    
    account_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    logger.info(f"账号已保存: {email} (ID: {account_id})")
    return account_id

def update_account_status(email: str, status: str):
    """更新账号状态"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if status == "verified":
        cursor.execute(
            "UPDATE accounts SET status = ?, verified_at = ? WHERE email = ?",
            (status, datetime.now(), email)
        )
    else:
        cursor.execute(
            "UPDATE accounts SET status = ? WHERE email = ?",
            (status, email)
        )
    
    conn.commit()
    conn.close()
    logger.info(f"账号状态更新: {email} -> {status}")

def get_all_accounts():
    """获取所有账号"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM accounts ORDER BY created_at DESC")
    accounts = cursor.fetchall()
    
    conn.close()
    return accounts

def get_verified_accounts():
    """获取已验证的账号"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT email, password FROM accounts WHERE status = 'verified'")
    accounts = cursor.fetchall()
    
    conn.close()
    return accounts
