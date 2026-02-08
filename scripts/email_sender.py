import json
import os
from datetime import datetime
from pathlib import Path
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EmailSender:
    """邮件发送器"""
    
    def __init__(self, config_path=None):
        self.config = self._load_config(config_path)
        self.smtp_connection = None
        
    def _load_config(self, config_path):
        """加载配置文件"""
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config.json"
        
        default_config = {
            "email": {
                "smtp_server": "smtp.qq.com",
                "smtp_port": 465,
                "use_tls": False,
                "sender": "",
                "auth_code": "",
                "receiver": "",
                "subject_template": "【Skills日报】{date} 热门技能趋势"
            }
        }
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    default_config["email"].update(config.get("email", {}))
                    return default_config
            except Exception as e:
                logger.error(f"加载配置失败: {e}")
        
        return default_config
    
    def _validate_config(self):
        """验证邮件配置"""
        email_config = self.config.get("email", {})
        
        required_fields = ["smtp_server", "sender", "auth_code", "receiver"]
        missing = [f for f in required_fields if not email_config.get(f)]
        
        if missing:
            logger.error(f"邮件配置缺失: {', '.join(missing)}")
            return False
        
        return True
    
    def _connect_smtp(self):
        """连接 SMTP 服务器"""
        import smtplib
        
        email_config = self.config.get("email", {})
        server = email_config.get("smtp_server")
        port = email_config.get("smtp_port", 465)
        use_tls = email_config.get("use_tls", False)
        
        try:
            if use_tls or port == 587:
                # TLS 连接
                smtp = smtplib.SMTP(server, port)
                smtp.starttls()
            elif port == 465:
                # SSL 连接
                smtp = smtplib.SMTP_SSL(server, port)
            else:
                # 普通连接
                smtp = smtplib.SMTP(server, port)
            
            smtp.ehlo()
            return smtp
            
        except Exception as e:
            logger.error(f"SMTP 连接失败: {e}")
            raise
    
    def _login(self, smtp):
        """登录 SMTP"""
        email_config = self.config.get("email", {})
        sender = email_config.get("sender")
        auth_code = email_config.get("auth_code")
        
        try:
            smtp.login(sender, auth_code)
            logger.info("SMTP 登录成功")
            return True
        except Exception as e:
            logger.error(f"SMTP 登录失败: {e}")
            return False
    
    def send_email(self, html_content, subject=None, receivers=None, text_content=None):
        """
        发送邮件
        
        Args:
            html_content: HTML 邮件内容
            subject: 邮件主题（可选，使用配置模板）
            receivers: 收件人列表（可选，使用配置）
            text_content: 纯文本内容（可选）
            
        Returns:
            bool: 发送是否成功
        """
        if not self._validate_config():
            return False
        
        email_config = self.config.get("email", {})
        sender = email_config.get("sender")
        
        # 处理收件人
        if receivers is None:
            receivers = email_config.get("receiver", "")
        
        if isinstance(receivers, str):
            receivers = [r.strip() for r in receivers.split(",") if r.strip()]
        
        if not receivers:
            logger.error("没有指定收件人")
            return False
        
        # 处理主题
        if subject is None:
            subject_template = email_config.get("subject_template", "Skills Trending Daily - {date}")
            subject = subject_template.format(date=datetime.now().strftime("%Y-%m-%d"))
        
        # 生成纯文本版本
        if text_content is None:
            text_content = self._html_to_text(html_content)
        
        # 构建邮件
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = sender
        msg['To'] = ", ".join(receivers)
        msg['Date'] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S +0000")
        
        # 添加纯文本和 HTML 版本
        part1 = MIMEText(text_content, 'plain', 'utf-8')
        part2 = MIMEText(html_content, 'html', 'utf-8')
        
        msg.attach(part1)
        msg.attach(part2)
        
        # 发送邮件（带重试）
        max_retries = 3
        for attempt in range(max_retries):
            try:
                logger.info(f"发送邮件 (尝试 {attempt + 1}/{max_retries})...")
                
                smtp = self._connect_smtp()
                
                if not self._login(smtp):
                    smtp.quit()
                    continue
                
                smtp.sendmail(sender, receivers, msg.as_string())
                smtp.quit()
                
                logger.info(f"邮件发送成功! 收件人: {', '.join(receivers)}")
                return True
                
            except Exception as e:
                logger.error(f"发送失败 (尝试 {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(2 ** attempt)  # 指数退避
                else:
                    logger.error("达到最大重试次数，发送失败")
                    return False
        
        return False
    
    def _html_to_text(self, html_content):
        """将 HTML 转换为纯文本"""
        try:
            # 简单的 HTML 标签移除
            import re
            text = re.sub(r'<style[^>]*>[^<]*</style>', '', html_content, flags=re.DOTALL)
            text = re.sub(r'<script[^>]*>[^<]*</script>', '', text, flags=re.DOTALL)
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text)
            return text.strip()
        except:
            return "请查看 HTML 版本的邮件"
    
    def send_test_email(self, test_content=None):
        """
        发送测试邮件
        
        Args:
            test_content: 测试内容（可选）
            
        Returns:
            bool: 发送是否成功
        """
        if test_content is None:
            test_content = """
            <html>
            <body>
                <h1>Skills Trending Daily - 测试邮件</h1>
                <p>这是一封测试邮件，用于验证邮件配置是否正确。</p>
                <p>如果您收到这封邮件，说明您的邮件配置已经生效！</p>
                <hr>
                <p>发送时间: {date}</p>
            </body>
            </html>
            """.format(date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        subject = "【测试】Skills Trending Daily - 邮件配置测试"
        
        return self.send_email(test_content, subject=subject)
    
    def send_report(self, html_report, date_str=None, stats=None):
        """
        发送日报
        
        Args:
            html_report: HTML 报告内容
            date_str: 日期字符串
            stats: 统计数据
            
        Returns:
            bool: 发送是否成功
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        # 构建主题
        email_config = self.config.get("email", {})
        subject_template = email_config.get("subject_template", "【Skills日报】{date} 热门技能趋势")
        
        # 添加统计信息到主题
        if stats:
            subject = f"【Skills日报】{date_str} | {stats.get('total', 0)}个技能 | {stats.get('new_count', 0)}个新星"
        else:
            subject = subject_template.format(date=date_str)
        
        return self.send_email(html_report, subject=subject)


def send_report(html_content, subject=None, config_path=None):
    """
    发送报告的便捷函数
    
    Args:
        html_content: HTML 内容
        subject: 主题
        config_path: 配置文件路径
        
    Returns:
        bool: 发送是否成功
    """
    sender = EmailSender(config_path)
    return sender.send_email(html_content, subject)


if __name__ == "__main__":
    import sys
    
    sender = EmailSender()
    
    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        print("发送测试邮件...")
        success = sender.send_test_email()
        if success:
            print("✅ 测试邮件发送成功！")
        else:
            print("❌ 测试邮件发送失败，请检查配置")
    else:
        print("使用方法:")
        print("  python email_sender.py --test  # 发送测试邮件")
        print("\n请确保 config.json 中配置了正确的邮件设置")
