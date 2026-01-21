"""Windsurf 注册插件"""
import random
import time
import pyautogui
from DrissionPage import ChromiumPage, ChromiumOptions
from loguru import logger

import sys
sys.path.insert(0, str(__file__).replace('\\', '/').rsplit('/', 3)[0])

from core.base_registration import BaseRegistration
from core.registry import PluginRegistry
from core.types import ToolType, AccountInfo


@PluginRegistry.register(ToolType.WINDSURF)
class WindsurfRegistration(BaseRegistration):
    """Windsurf 自动注册"""
    
    TOOL_TYPE = ToolType.WINDSURF
    TOOL_NAME = "Windsurf"
    SIGNUP_URL = "https://windsurf.com/account/register"
    
    def __init__(self):
        super().__init__()
        self.page: ChromiumPage = None
    
    def start_browser(self) -> bool:
        """启动浏览器"""
        try:
            co = ChromiumOptions()
            co.set_argument('--disable-blink-features=AutomationControlled')
            self.page = ChromiumPage(addr_or_opts=co)
            logger.info(f"[{self.TOOL_NAME}] 浏览器已启动")
            return True
        except Exception as e:
            logger.error(f"[{self.TOOL_NAME}] 启动浏览器失败: {e}")
            return False
    
    def close_browser(self):
        """关闭浏览器"""
        try:
            if self.page:
                self.page.close()
        except:
            pass
        logger.info(f"[{self.TOOL_NAME}] 浏览器页面已关闭")
    
    def navigate_to_signup(self) -> bool:
        """导航到注册页面"""
        try:
            self.page.get(self.SIGNUP_URL)
            time.sleep(5)
            logger.info(f"[{self.TOOL_NAME}] 已打开注册页面")
            return True
        except Exception as e:
            logger.error(f"[{self.TOOL_NAME}] 打开注册页面失败: {e}")
            return False
    
    def _random_delay(self, min_sec: float = 0.5, max_sec: float = 1.5):
        """随机延迟"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def _type_slowly(self, element, text: str):
        """输入文本"""
        element.click()
        self._random_delay(0.3, 0.6)
        element.clear(by_js=True)
        self._random_delay(0.2, 0.4)
        element.input(text, clear=True)
        self._random_delay(0.2, 0.5)
    
    def fill_registration_form(self, account: AccountInfo) -> bool:
        """填写注册表单（两步）"""
        try:
            # 第一步：姓名、邮箱
            self._random_delay(2, 3)
            
            first_name_input = self.page.ele('@@placeholder=Your first name')
            self._type_slowly(first_name_input, account.first_name)
            logger.info(f"[{self.TOOL_NAME}] 已填写 First name: {account.first_name}")
            
            self._random_delay(0.8, 1.5)
            
            last_name_input = self.page.ele('@@placeholder=Your last name')
            self._type_slowly(last_name_input, account.last_name)
            logger.info(f"[{self.TOOL_NAME}] 已填写 Last name: {account.last_name}")
            
            self._random_delay(0.8, 1.5)
            
            email_input = self.page.ele('@@placeholder=Enter your email address')
            self._type_slowly(email_input, account.email)
            logger.info(f"[{self.TOOL_NAME}] 已填写 Email: {account.email}")
            
            self._random_delay(1, 2)
            
            checkbox = self.page.ele('@@type=checkbox')
            if checkbox:
                checkbox.click()
                logger.info(f"[{self.TOOL_NAME}] 已勾选同意条款")
            
            self._random_delay(1, 2)
            
            continue_btn = self.page.ele('@@text()=Continue')
            continue_btn.click()
            logger.info(f"[{self.TOOL_NAME}] 已点击 Continue（第一步）")
            
            self._random_delay(2, 3)
            
            # 第二步：密码
            password_input = self.page.ele('@@placeholder=Create password')
            self._type_slowly(password_input, account.password)
            logger.info(f"[{self.TOOL_NAME}] 已填写密码")
            
            self._random_delay(0.8, 1.5)
            
            confirm_input = self.page.ele('@@placeholder=Confirm password')
            self._type_slowly(confirm_input, account.password)
            logger.info(f"[{self.TOOL_NAME}] 已填写确认密码")
            
            self._random_delay(1.5, 2.5)
            
            continue_btn = self.page.ele('@@text()=Continue')
            continue_btn.click()
            logger.info(f"[{self.TOOL_NAME}] 已点击 Continue（第二步）")
            
            self._random_delay(3, 4)
            return True
            
        except Exception as e:
            logger.error(f"[{self.TOOL_NAME}] 填写表单失败: {e}")
            return False
    
    def handle_captcha(self, timeout: int = 120) -> bool:
        """处理 Turnstile 验证"""
        try:
            logger.info(f"[{self.TOOL_NAME}] 检测 Turnstile 验证...")
            self._random_delay(2, 3)
            
            # 使用 PyAutoGUI 点击 Turnstile
            clicked = False
            try:
                window_info = self.page.run_js("""
                    const widget = document.querySelector('[id*="cf-chl-widget"]');
                    if (!widget) return null;
                    let container = widget.parentElement;
                    while (container) {
                        const rect = container.getBoundingClientRect();
                        if (rect.width > 200 && rect.height > 50) {
                            return { 
                                x: rect.x, y: rect.y, 
                                width: rect.width, height: rect.height,
                                screenX: window.screenX, screenY: window.screenY,
                                outerHeight: window.outerHeight, innerHeight: window.innerHeight
                            };
                        }
                        container = container.parentElement;
                    }
                    return null;
                """)
                
                if window_info:
                    toolbar_height = window_info['outerHeight'] - window_info['innerHeight']
                    screen_x = int(window_info['screenX'] + window_info['x'] + 30)
                    screen_y = int(window_info['screenY'] + toolbar_height + window_info['y'] + window_info['height'] / 2)
                    pyautogui.click(screen_x, screen_y)
                    clicked = True
                    logger.info(f"[{self.TOOL_NAME}] 已点击 Turnstile")
                    self._random_delay(3, 4)
            except Exception as e:
                logger.warning(f"[{self.TOOL_NAME}] PyAutoGUI 点击失败: {e}")
            
            if not clicked:
                logger.info(f"[{self.TOOL_NAME}] >>> 请手动点击验证 <<<")
            
            # 等待 Continue 按钮
            for i in range(timeout):
                try:
                    continue_btn = self.page.ele('@@text()=Continue', timeout=1)
                    if continue_btn and not continue_btn.attr('disabled'):
                        self._random_delay(1, 2)
                        continue_btn.click()
                        logger.info(f"[{self.TOOL_NAME}] 验证通过")
                        self._random_delay(3, 4)
                        return True
                except:
                    pass
                
                if i % 15 == 0 and i > 0:
                    logger.info(f"[{self.TOOL_NAME}] 等待验证... ({i}s)")
                time.sleep(1)
            
            logger.error(f"[{self.TOOL_NAME}] 验证超时")
            return False
            
        except Exception as e:
            logger.error(f"[{self.TOOL_NAME}] 验证失败: {e}")
            return False
    
    def input_verification_code(self, code: str) -> bool:
        """输入验证码"""
        try:
            self._random_delay(1, 2)
            
            code_inputs = self.page.eles('tag:input@@type=text')
            
            if len(code_inputs) >= 6:
                for i, digit in enumerate(code[:6]):
                    code_inputs[i].click()
                    self._random_delay(0.1, 0.2)
                    code_inputs[i].input(digit)
                    self._random_delay(0.1, 0.3)
                logger.info(f"[{self.TOOL_NAME}] 已输入验证码: {code}")
            else:
                first_input = self.page.ele('tag:input@@type=text', timeout=5)
                if first_input:
                    first_input.click()
                    for digit in code:
                        pyautogui.press(digit)
                        self._random_delay(0.1, 0.2)
                    logger.info(f"[{self.TOOL_NAME}] 已输入验证码: {code}")
            
            self._random_delay(2, 3)
            
            try:
                create_btn = self.page.ele('@@text()=Create account', timeout=3)
                if create_btn:
                    create_btn.click()
                    logger.info(f"[{self.TOOL_NAME}] 已点击 Create account")
            except:
                pass
            
            time.sleep(5)
            return True
            
        except Exception as e:
            logger.error(f"[{self.TOOL_NAME}] 输入验证码失败: {e}")
            return False
    
    def check_registration_success(self) -> bool:
        """检查注册是否成功"""
        try:
            current_url = self.page.url
            logger.info(f"[{self.TOOL_NAME}] 当前 URL: {current_url}")
            
            success_indicators = ['dashboard', 'welcome', 'success', 'profile', 'verify', 'download']
            
            for indicator in success_indicators:
                if indicator in current_url.lower():
                    logger.info(f"[{self.TOOL_NAME}] 注册成功！")
                    return True
            
            page_text = self.page.html
            if 'success' in page_text.lower() or 'welcome' in page_text.lower():
                logger.info(f"[{self.TOOL_NAME}] 注册成功！")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"[{self.TOOL_NAME}] 检查注册状态失败: {e}")
            return False
