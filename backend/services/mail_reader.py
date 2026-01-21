import poplib
import email
import re
import time
from email.header import decode_header
from loguru import logger
from config import Config

class MailReader:
    """163 邮箱读取器（POP3），用于获取验证码/验证链接"""
    
    def __init__(self):
        self.pop = None
    
    def connect(self) -> bool:
        """连接到 163 邮箱 POP3 服务器"""
        try:
            self.pop = poplib.POP3_SSL("pop.163.com", 995)
            self.pop.user(Config.MAIL_163_USER)
            self.pop.pass_(Config.MAIL_163_PASSWORD)
            count, size = self.pop.stat()
            logger.info(f"成功连接到 163 邮箱 (POP3)，共 {count} 封邮件")
            return True
        except Exception as e:
            logger.error(f"连接 163 邮箱失败: {e}")
            return False
    
    def reconnect(self) -> bool:
        """重新连接"""
        self.disconnect()
        return self.connect()
    
    def disconnect(self):
        """断开连接"""
        if self.pop:
            try:
                self.pop.quit()
            except:
                pass
            self.pop = None
    
    def wait_for_verification_email(
        self, 
        to_email: str, 
        timeout: int = 120,
        poll_interval: int = 5
    ) -> str | None:
        """
        等待验证邮件并提取验证链接或验证码
        
        Args:
            to_email: 目标邮箱地址（Cloudflare 中转的地址）
            timeout: 超时时间（秒）
            poll_interval: 轮询间隔（秒）
        
        Returns:
            验证链接或验证码，失败返回 None
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            result = self._search_verification_email(to_email)
            if result:
                return result
            
            logger.info(f"等待验证邮件... ({int(time.time() - start_time)}s)")
            time.sleep(poll_interval)
        
        logger.error("等待验证邮件超时")
        return None
    
    def _search_verification_email(self, to_email: str) -> str | None:
        """搜索验证邮件（POP3）"""
        try:
            # 每次搜索前重新连接
            if not self.reconnect():
                return None
            
            count, _ = self.pop.stat()
            if count == 0:
                return None
            
            # 从最新的邮件开始搜索（最多检查20封）
            for i in range(count, max(0, count - 20), -1):
                try:
                    # 获取邮件
                    resp, lines, octets = self.pop.retr(i)
                    msg_content = b'\r\n'.join(lines)
                    msg = email.message_from_bytes(msg_content)
                    
                    # 检查发件人是否来自 Codeium/Windsurf
                    from_header = msg.get("From", "").lower()
                    subject = msg.get("Subject", "").lower()
                    
                    if "codeium" not in from_header and "windsurf" not in from_header:
                        if "verify" not in subject and "confirm" not in subject:
                            continue
                    
                    # 检查收件人是否匹配
                    to_header = msg.get("To", "")
                    if to_email.lower() not in to_header.lower():
                        continue
                    
                    # 提取邮件正文
                    body = self._get_email_body(msg)
                    
                    # 提取验证链接
                    link = self._extract_verification_link(body)
                    if link:
                        logger.info(f"找到验证链接")
                        return link
                    
                    # 提取验证码
                    code = self._extract_verification_code(body)
                    if code:
                        logger.info(f"找到验证码: {code}")
                        return code
                        
                except Exception as e:
                    logger.warning(f"读取邮件 {i} 失败: {e}")
                    continue
            
            return None
            
        except Exception as e:
            logger.error(f"搜索邮件失败: {e}")
            return None
    
    def _get_email_body(self, msg) -> str:
        """提取邮件正文"""
        body = ""
        
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain" or content_type == "text/html":
                    try:
                        payload = part.get_payload(decode=True)
                        charset = part.get_content_charset() or 'utf-8'
                        body += payload.decode(charset, errors='ignore')
                    except:
                        pass
        else:
            try:
                payload = msg.get_payload(decode=True)
                charset = msg.get_content_charset() or 'utf-8'
                body = payload.decode(charset, errors='ignore')
            except:
                pass
        
        return body
    
    def _extract_verification_link(self, body: str) -> str | None:
        """提取验证链接"""
        # 匹配 Codeium 验证链接
        patterns = [
            r'https://codeium\.com/[^\s<>"\']+verify[^\s<>"\']*',
            r'https://[^\s<>"\']*codeium[^\s<>"\']*token=[^\s<>"\']+',
            r'https://[^\s<>"\']*windsurf[^\s<>"\']*verify[^\s<>"\']*',
            r'href=["\']?(https://[^"\'>\s]+)["\']?',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, body, re.IGNORECASE)
            for match in matches:
                if 'verify' in match.lower() or 'confirm' in match.lower() or 'token' in match.lower():
                    return match
        
        return None
    
    def _extract_verification_code(self, body: str) -> str | None:
        """提取验证码（6位数字）"""
        pattern = r'\b(\d{6})\b'
        matches = re.findall(pattern, body)
        if matches:
            return matches[0]
        return None
