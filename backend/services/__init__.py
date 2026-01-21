# 共享服务
from .email_generator import generate_email, generate_password, generate_name
from .mail_reader import MailReader

__all__ = ['generate_email', 'generate_password', 'generate_name', 'MailReader']
