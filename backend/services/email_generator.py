import random
import string
from faker import Faker
from config import Config

fake = Faker()

def generate_random_email() -> str:
    """生成随机邮箱地址，使用 Cloudflare 中转域名"""
    prefix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"{prefix}@{Config.CF_EMAIL_DOMAIN}"

def generate_random_password(length: int = 16) -> str:
    """生成随机密码，包含大小写字母、数字和特殊字符"""
    lower = string.ascii_lowercase
    upper = string.ascii_uppercase
    digits = string.digits
    special = "!@#$%^&*"
    
    # 确保至少包含每种字符
    password = [
        random.choice(lower),
        random.choice(upper),
        random.choice(digits),
        random.choice(special),
    ]
    
    # 填充剩余长度
    all_chars = lower + upper + digits + special
    password += random.choices(all_chars, k=length - 4)
    
    # 打乱顺序
    random.shuffle(password)
    return ''.join(password)

def generate_username() -> str:
    """生成随机用户名"""
    return fake.user_name() + str(random.randint(100, 999))

def generate_name() -> tuple[str, str]:
    """生成随机姓名"""
    return fake.first_name(), fake.last_name()
