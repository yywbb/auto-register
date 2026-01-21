import random
import time
from DrissionPage import ChromiumPage, ChromiumOptions
from loguru import logger
from config import Config
import pyautogui

class WindsurfRegistration:
    """Windsurf 自动注册类（使用 DrissionPage）"""
    
    def __init__(self):
        self.page: ChromiumPage = None
    
    def start_browser(self):
        """启动浏览器（接管用户真实 Chrome）"""
        co = ChromiumOptions()
        co.set_argument('--disable-blink-features=AutomationControlled')
        
        # 尝试接管已打开的浏览器
        try:
            self.page = ChromiumPage(addr_or_opts=co)
            logger.info("浏览器已启动（DrissionPage 模式）")
        except Exception as e:
            logger.error(f"启动浏览器失败: {e}")
            raise
    
    def close_browser(self):
        """关闭浏览器"""
        # 不关闭浏览器，只关闭标签页
        try:
            if self.page:
                self.page.close()
        except:
            pass
        logger.info("浏览器页面已关闭")
    
    def navigate_to_signup(self):
        """导航到注册页面"""
        self.page.get(Config.WINDSURF_SIGNUP_URL)
        time.sleep(5)
        logger.info(f"已打开注册页面: {self.page.url}")
    
    def _random_delay(self, min_sec: float = 0.5, max_sec: float = 1.5):
        """随机延迟"""
        time.sleep(random.uniform(min_sec, max_sec))
    
    def _type_slowly(self, element, text: str):
        """逐字符缓慢输入"""
        element.click()
        self._random_delay(0.3, 0.6)
        # 清空输入框
        element.clear(by_js=True)
        self._random_delay(0.2, 0.4)
        # 使用 input 方法直接输入完整文本
        element.input(text, clear=True)
        self._random_delay(0.2, 0.5)
    
    def fill_step1(self, email: str, first_name: str, last_name: str) -> bool:
        """填写第一步表单：姓名、邮箱、同意条款"""
        try:
            self._random_delay(2, 3)
            
            # 填写 First name
            first_name_input = self.page.ele('@@placeholder=Your first name')
            self._type_slowly(first_name_input, first_name)
            logger.info(f"已填写 First name: {first_name}")
            
            self._random_delay(0.8, 1.5)
            
            # 填写 Last name
            last_name_input = self.page.ele('@@placeholder=Your last name')
            self._type_slowly(last_name_input, last_name)
            logger.info(f"已填写 Last name: {last_name}")
            
            self._random_delay(0.8, 1.5)
            
            # 填写 Email
            email_input = self.page.ele('@@placeholder=Enter your email address')
            self._type_slowly(email_input, email)
            logger.info(f"已填写 Email: {email}")
            
            self._random_delay(1, 2)
            
            # 勾选同意条款
            checkbox = self.page.ele('@@type=checkbox')
            if checkbox:
                checkbox.click()
                logger.info("已勾选同意条款")
            
            self._random_delay(1, 2)
            
            # 点击 Continue
            continue_btn = self.page.ele('@@text()=Continue')
            continue_btn.click()
            logger.info("已点击 Continue（第一步）")
            
            self._random_delay(2, 3)
            return True
            
        except Exception as e:
            logger.error(f"填写第一步表单失败: {e}")
            return False
    
    def fill_step2(self, password: str) -> bool:
        """填写第二步表单：密码"""
        try:
            self._random_delay(1.5, 2.5)
            
            # 填写密码
            password_input = self.page.ele('@@placeholder=Create password')
            self._type_slowly(password_input, password)
            logger.info("已填写密码")
            
            self._random_delay(0.8, 1.5)
            
            # 填写确认密码
            confirm_input = self.page.ele('@@placeholder=Confirm password')
            self._type_slowly(confirm_input, password)
            logger.info("已填写确认密码")
            
            self._random_delay(1.5, 2.5)
            
            # 点击 Continue
            continue_btn = self.page.ele('@@text()=Continue')
            continue_btn.click()
            logger.info("已点击 Continue（第二步）")
            
            self._random_delay(3, 4)
            return True
            
        except Exception as e:
            logger.error(f"填写第二步表单失败: {e}")
            return False
    
    def handle_turnstile(self, timeout: int = 120) -> bool:
        """处理 Cloudflare Turnstile 人机验证（自动点击）"""
        try:
            logger.info("检测到 Turnstile 验证，尝试自动点击...")
            self._random_delay(2, 3)
            
            # 通过 PyAutoGUI 真实鼠标点击 Turnstile 复选框
            clicked = False
            try:
                # 获取浏览器窗口位置和 Turnstile 容器位置
                window_info = self.page.run_js("""
                    const widget = document.querySelector('[id*="cf-chl-widget"]');
                    if (!widget) return null;
                    let container = widget.parentElement;
                    while (container) {
                        const rect = container.getBoundingClientRect();
                        if (rect.width > 200 && rect.height > 50) {
                            return { 
                                x: rect.x, 
                                y: rect.y, 
                                width: rect.width, 
                                height: rect.height,
                                screenX: window.screenX,
                                screenY: window.screenY,
                                outerHeight: window.outerHeight,
                                innerHeight: window.innerHeight
                            };
                        }
                        container = container.parentElement;
                    }
                    return null;
                """)
                
                if window_info:
                    # 计算屏幕绝对坐标
                    toolbar_height = window_info['outerHeight'] - window_info['innerHeight']
                    screen_x = int(window_info['screenX'] + window_info['x'] + 30)
                    screen_y = int(window_info['screenY'] + toolbar_height + window_info['y'] + window_info['height'] / 2)
                    
                    # 使用 PyAutoGUI 真实鼠标点击
                    pyautogui.click(screen_x, screen_y)
                    clicked = True
                    logger.info(f"已点击 Turnstile 复选框 (屏幕坐标: {screen_x}, {screen_y})")
                    self._random_delay(3, 4)
            except Exception as e:
                logger.warning(f"PyAutoGUI 点击失败: {e}")
            
            if not clicked:
                logger.info(">>> 请手动点击人机验证复选框 <<<")
            
            # 等待 Continue 按钮变为可点击状态
            for i in range(timeout):
                try:
                    continue_btn = self.page.ele('@@text()=Continue', timeout=1)
                    if continue_btn and not continue_btn.attr('disabled'):
                        self._random_delay(1, 2)
                        continue_btn.click()
                        logger.info("验证通过，已点击 Continue")
                        self._random_delay(3, 4)
                        return True
                except:
                    pass
                
                if i % 15 == 0 and i > 0:
                    logger.info(f"等待验证中... ({i}s)")
                
                time.sleep(1)
            
            logger.error("Turnstile 验证超时")
            return False
            
        except Exception as e:
            logger.error(f"Turnstile 验证失败: {e}")
            return False
    
    def handle_verification(self, verification_link: str):
        """处理验证链接"""
        try:
            self.page.get(verification_link)
            time.sleep(3)
            logger.info("已访问验证链接")
            return True
        except Exception as e:
            logger.error(f"验证失败: {e}")
            return False
    
    def input_verification_code(self, code: str):
        """输入验证码（6个独立输入框）"""
        try:
            self._random_delay(1, 2)
            
            # 查找所有验证码输入框
            code_inputs = self.page.eles('tag:input@@type=text')
            
            if len(code_inputs) >= 6:
                # 逐个输入验证码数字
                for i, digit in enumerate(code[:6]):
                    code_inputs[i].click()
                    self._random_delay(0.1, 0.2)
                    code_inputs[i].input(digit)
                    self._random_delay(0.1, 0.3)
                logger.info(f"已输入验证码: {code}")
            else:
                # 备用方案：直接输入到第一个输入框
                first_input = self.page.ele('tag:input@@type=text', timeout=5)
                if first_input:
                    first_input.click()
                    # 逐字符输入，自动跳转到下一个输入框
                    for digit in code:
                        pyautogui.press(digit)
                        self._random_delay(0.1, 0.2)
                    logger.info(f"已输入验证码: {code}")
            
            self._random_delay(2, 3)
            
            # 查找提交按钮 (Create account)
            try:
                create_btn = self.page.ele('@@text()=Create account', timeout=3)
                if create_btn:
                    create_btn.click()
                    logger.info("已点击 Create account")
            except:
                pass
            
            time.sleep(5)
            return True
            
        except Exception as e:
            logger.error(f"输入验证码失败: {e}")
            return False
    
    def check_registration_success(self) -> bool:
        """检查注册是否成功"""
        try:
            current_url = self.page.url
            logger.info(f"当前页面 URL: {current_url}")
            
            success_indicators = ['dashboard', 'welcome', 'success', 'profile', 'verify', 'download']
            
            for indicator in success_indicators:
                if indicator in current_url.lower():
                    logger.info("注册流程完成！")
                    return True
            
            page_text = self.page.html
            if 'success' in page_text.lower() or 'welcome' in page_text.lower():
                logger.info("注册流程完成！")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"检查注册状态失败: {e}")
            return False
    
    def screenshot(self, filename: str = "screenshot.png"):
        """截图保存"""
        self.page.get_screenshot(path=filename)
        logger.info(f"截图已保存: {filename}")
