import time
from loguru import logger
from config import Config
from email_generator import generate_random_email, generate_random_password, generate_name
from mail_reader import MailReader
from browser_automation_dp import WindsurfRegistration
from database import init_db, save_account, update_account_status

logger.add("windsurf_register.log", rotation="10 MB")

# 初始化数据库
init_db()

def register_windsurf():
    """执行 Windsurf 自动注册"""
    
    # 生成随机信息
    email = generate_random_email()
    password = generate_random_password()
    first_name, last_name = generate_name()
    logger.info(f"生成注册邮箱: {email}")
    logger.info(f"生成随机密码: {password}")
    logger.info(f"生成姓名: {first_name} {last_name}")
    
    # 初始化邮箱读取器
    mail_reader = MailReader()
    mail_connected = mail_reader.connect()
    if not mail_connected:
        logger.warning("无法连接邮箱，将跳过邮件验证步骤")
    
    # 初始化浏览器自动化
    registration = WindsurfRegistration()
    
    try:
        # 启动浏览器
        registration.start_browser()
        
        # 打开注册页面
        registration.navigate_to_signup()
        
        # 保存账号到数据库（状态：pending）
        save_account(email, password, "pending")
        
        # 第一步：填写姓名、邮箱、同意条款
        if not registration.fill_step1(email, first_name, last_name):
            update_account_status(email, "failed")
            logger.error("填写第一步表单失败")
            return False
        
        registration.screenshot("after_step1.png")
        
        # 第二步：填写密码
        if not registration.fill_step2(password):
            update_account_status(email, "failed")
            logger.error("填写第二步表单失败")
            return False
        
        registration.screenshot("after_step2.png")
        
        # 第三步：Cloudflare Turnstile 人机验证
        if not registration.handle_turnstile(timeout=120):
            update_account_status(email, "failed")
            logger.error("Turnstile 验证失败")
            return False
        
        registration.screenshot("after_turnstile.png")
        
        # 等待验证邮件
        logger.info("等待验证邮件（最长等待180秒）...")
        verification = mail_reader.wait_for_verification_email(email, timeout=180)
        
        if not verification:
            logger.warning("未自动收到验证邮件，请手动输入验证码")
            verification = input("请输入验证码（或直接回车跳过）: ").strip()
            if not verification:
                logger.error("未提供验证码")
                return False
        
        logger.info(f"收到验证信息: {verification}")
        
        # 处理验证
        if verification.startswith("http"):
            registration.handle_verification(verification)
        else:
            registration.input_verification_code(verification)
        
        registration.screenshot("after_verify.png")
        
        # 检查是否成功
        success = registration.check_registration_success()
        
        if success:
            update_account_status(email, "verified")
            logger.info(f"注册成功！邮箱: {email}, 密码: {password}")
            return True
        else:
            update_account_status(email, "unverified")
            logger.warning("注册可能未完成，请检查截图")
            return False
        
    except Exception as e:
        logger.error(f"注册过程出错: {e}")
        try:
            registration.screenshot("error.png")
        except:
            pass
        return False
        
    finally:
        mail_reader.disconnect()
        registration.close_browser()

def batch_register(count: int = 1):
    """批量注册"""
    success_count = 0
    
    for i in range(count):
        logger.info(f"=== 开始第 {i+1}/{count} 次注册 ===")
        
        if register_windsurf():
            success_count += 1
        
        # 间隔一段时间避免被检测
        if i < count - 1:
            logger.info("等待 30 秒后继续...")
            time.sleep(30)
    
    logger.info(f"批量注册完成: 成功 {success_count}/{count}")

def list_accounts():
    """列出所有账号"""
    from database import get_all_accounts
    accounts = get_all_accounts()
    
    if not accounts:
        print("暂无账号记录")
        return
    
    print(f"\n{'ID':<5} {'邮箱':<35} {'密码':<20} {'状态':<10} {'创建时间'}")
    print("-" * 100)
    for acc in accounts:
        print(f"{acc[0]:<5} {acc[1]:<35} {acc[2]:<20} {acc[3]:<10} {acc[4]}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Windsurf 自动注册工具")
    parser.add_argument("-n", "--count", type=int, default=1, help="注册数量")
    parser.add_argument("-l", "--list", action="store_true", help="列出所有账号")
    args = parser.parse_args()
    
    # 列出账号
    if args.list:
        list_accounts()
        return
    
    # 检查配置
    if not Config.CF_EMAIL_DOMAIN:
        logger.error("请配置 CF_EMAIL_DOMAIN（Cloudflare 中转邮箱域名）")
        return
    
    if not Config.MAIL_163_USER or not Config.MAIL_163_PASSWORD:
        logger.error("请配置 163 邮箱账号和授权码")
        return
    
    batch_register(args.count)

if __name__ == "__main__":
    main()
