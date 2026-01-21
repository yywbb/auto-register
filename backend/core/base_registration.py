"""注册基类 - 所有工具插件需要继承此类"""
from abc import ABC, abstractmethod
from typing import Optional
from loguru import logger

from .types import AccountInfo, RegistrationResult, RegistrationStatus, ToolType


class BaseRegistration(ABC):
    """注册基类"""
    
    # 子类必须定义
    TOOL_TYPE: ToolType = None
    TOOL_NAME: str = ""
    SIGNUP_URL: str = ""
    
    def __init__(self):
        self.page = None
        self.browser = None
    
    @abstractmethod
    def start_browser(self) -> bool:
        """启动浏览器"""
        pass
    
    @abstractmethod
    def close_browser(self):
        """关闭浏览器"""
        pass
    
    @abstractmethod
    def navigate_to_signup(self) -> bool:
        """导航到注册页面"""
        pass
    
    @abstractmethod
    def fill_registration_form(self, account: AccountInfo) -> bool:
        """填写注册表单"""
        pass
    
    @abstractmethod
    def handle_captcha(self, timeout: int = 120) -> bool:
        """处理验证码/人机验证"""
        pass
    
    @abstractmethod
    def input_verification_code(self, code: str) -> bool:
        """输入邮箱验证码"""
        pass
    
    @abstractmethod
    def check_registration_success(self) -> bool:
        """检查注册是否成功"""
        pass
    
    def screenshot(self, filename: str = "screenshot.png"):
        """截图"""
        if self.page:
            try:
                self.page.get_screenshot(path=filename)
                logger.info(f"截图已保存: {filename}")
            except Exception as e:
                logger.warning(f"截图失败: {e}")
    
    def register(self, account: AccountInfo, verification_code: Optional[str] = None) -> RegistrationResult:
        """执行完整注册流程"""
        try:
            logger.info(f"[{self.TOOL_NAME}] 开始注册: {account.email}")
            
            if not self.start_browser():
                return RegistrationResult(False, account, RegistrationStatus.FAILED, "浏览器启动失败")
            
            if not self.navigate_to_signup():
                return RegistrationResult(False, account, RegistrationStatus.FAILED, "无法打开注册页面")
            
            if not self.fill_registration_form(account):
                return RegistrationResult(False, account, RegistrationStatus.FAILED, "填写表单失败")
            
            if not self.handle_captcha():
                return RegistrationResult(False, account, RegistrationStatus.TURNSTILE_FAILED, "验证码处理失败")
            
            # 等待验证码
            if verification_code:
                if not self.input_verification_code(verification_code):
                    return RegistrationResult(False, account, RegistrationStatus.UNVERIFIED, "验证码输入失败")
                
                if self.check_registration_success():
                    return RegistrationResult(True, account, RegistrationStatus.VERIFIED, "注册成功")
                else:
                    return RegistrationResult(False, account, RegistrationStatus.UNVERIFIED, "注册未完成")
            
            return RegistrationResult(True, account, RegistrationStatus.PENDING, "等待邮箱验证")
            
        except Exception as e:
            logger.error(f"[{self.TOOL_NAME}] 注册异常: {e}")
            return RegistrationResult(False, account, RegistrationStatus.FAILED, str(e))
        finally:
            self.close_browser()
