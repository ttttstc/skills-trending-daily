import json
import os
from datetime import datetime
from jinja2 import Template
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# 模拟 AI 分析逻辑（实际运行时会调用本地 LLM 接口）
def ai_analyze(name, desc):
    # 这里是 LLM 处理的逻辑占位
    return f"该技能在 {name[:3]} 领域具有显著的效率提升潜力，建议作为 DevOps 链路优化的备选工具。"

def run_daily_report():
    data_path = r"C:\Users\泥巴猪\.openclaw\skills\skills-trending-daily\data.json"
    if not os.path.exists(data_path):
        print("Error: No data found. Run crawler first.")
        return

    with open(data_path, "r", encoding="utf-8") as f:
        skills = json.load(f)

    # 增强数据（AI 分析）
    for s in skills:
        s["ai_summary"] = ai_analyze(s["name"], s["description"])
        s["trend"] = "持续上升" # 以后可以根据历史数据对比计算

    # 渲染模板
    template_path = r"C:\Users\泥巴猪\.openclaw\skills\skills-trending-daily\templates\huawei_report.html"
    with open(template_path, "r", encoding="utf-8") as f:
        template = Template(f.read())
    
    html_output = template.render(skills=skills, date=datetime.now().strftime("%Y-%m-%d"))

    # 发送邮件逻辑
    sender = "423310463@qq.com"
    auth_code = "ozpgxbcfvuwdcaig"
    receiver = "423310463@qq.com"

    msg = MIMEMultipart()
    msg["From"] = sender
    msg["To"] = receiver
    msg["Subject"] = f"【Huawei Design】Skills Trending Daily - {datetime.now().strftime('%Y-%m-%d')}"
    msg.attach(MIMEText(html_output, "html"))

    try:
        server = smtplib.SMTP_SSL("smtp.qq.com", 465)
        server.login(sender, auth_code)
        server.sendmail(sender, [receiver], msg.as_string())
        server.quit()
        print("Daily Report Sent Successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")

if __name__ == "__main__":
    run_daily_report()
