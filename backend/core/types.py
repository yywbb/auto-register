"""类型定义"""
from enum import Enum
from dataclasses import dataclass
from typing import Optional
from datetime import datetime


class ToolType(str, Enum):
    """支持的工具类型"""
    WINDSURF = "windsurf"
    CURSOR = "cursor"
    KIRO = "kiro"


class RegistrationStatus(str, Enum):
    """注册状态"""
    PENDING = "pending"
    VERIFIED = "verified"
    UNVERIFIED = "unverified"
    FAILED = "failed"
    NO_EMAIL = "no_email"
    TURNSTILE_FAILED = "turnstile_failed"


@dataclass
class AccountInfo:
    """账号信息"""
    email: str
    password: str
    first_name: str = ""
    last_name: str = ""


@dataclass
class RegistrationResult:
    """注册结果"""
    success: bool
    account: Optional[AccountInfo] = None
    status: RegistrationStatus = RegistrationStatus.PENDING
    message: str = ""
    verification_code: Optional[str] = None
