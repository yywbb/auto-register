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
            tool TEXT NOT NULL DEFAULT 'windsurf',
            email TEXT NOT NULL,
            password TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            verified_at TIMESTAMP,
            UNIQUE(tool, email)
        )
    """)
    
    conn.commit()
    conn.close()
    logger.info(f"数据库初始化完成: {DB_PATH}")

def save_account(email: str, password: str, tool: str = "windsurf", status: str = "pending") -> int:
    """保存账号信息"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO accounts (tool, email, password, status) VALUES (?, ?, ?, ?)",
        (tool, email, password, status)
    )
    
    account_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    logger.info(f"[{tool}] 账号已保存: {email} (ID: {account_id})")
    return account_id

def update_account_status(email: str, status: str, tool: str = "windsurf"):
    """更新账号状态"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if status == "verified":
        cursor.execute(
            "UPDATE accounts SET status = ?, verified_at = ? WHERE email = ? AND tool = ?",
            (status, datetime.now(), email, tool)
        )
    else:
        cursor.execute(
            "UPDATE accounts SET status = ? WHERE email = ? AND tool = ?",
            (status, email, tool)
        )
    
    conn.commit()
    conn.close()
    logger.info(f"[{tool}] 账号状态更新: {email} -> {status}")

def get_all_accounts(tool: str = None):
    """获取所有账号"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if tool:
        cursor.execute("SELECT * FROM accounts WHERE tool = ? ORDER BY created_at DESC", (tool,))
    else:
        cursor.execute("SELECT * FROM accounts ORDER BY created_at DESC")
    accounts = cursor.fetchall()
    
    conn.close()
    return accounts

def get_verified_accounts(tool: str = None):
    """获取已验证的账号"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if tool:
        cursor.execute("SELECT tool, email, password FROM accounts WHERE status = 'verified' AND tool = ?", (tool,))
    else:
        cursor.execute("SELECT tool, email, password FROM accounts WHERE status = 'verified'")
    accounts = cursor.fetchall()
    
    conn.close()
    return accounts

def get_tool_stats():
    """获取各工具统计信息"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT tool, 
               COUNT(*) as total,
               SUM(CASE WHEN status = 'verified' THEN 1 ELSE 0 END) as verified
        FROM accounts 
        GROUP BY tool
    """)
    stats = cursor.fetchall()
    
    conn.close()
    return {row[0]: {"total": row[1], "verified": row[2]} for row in stats}
