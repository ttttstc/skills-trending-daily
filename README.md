# Skills Trending Daily

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT">
  <img src="https://img.shields.io/badge/Playwright-Passing-brightgreen.svg" alt="Playwright">
</p>

<p align="center">
  <b>自动化技能趋势追踪系统</b> - 每日抓取 skills.sh 热门技能排行，智能分析并生成华为风格邮件报告
</p>

---

## ✨ 功能特性

- 📊 **排行榜抓取** - 使用 Playwright 动态渲染获取 Top 100 技能排行
- 🔍 **详情抓取** - 抓取热门技能的详细信息，包含真实可点击的技能链接
- 🤖 **AI 分析** - 使用 Gemini API 自动总结、分类、提取价值（可选）
- 📈 **趋势计算** - 排名变化、安装量变化计算
- 📧 **邮件报告** - 专业华为风格 HTML 邮件，支持多收件人
- 🚀 **CI/CD 专题** - 新增 CI/CD Pipeline 深度分析章节

---

## 🚀 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/yourusername/skills-trending-daily.git
cd skills-trending-daily
```

### 2. 安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium

# 如需使用 Gemini AI 分析（可选）
pip install google-generativeai
```

### 3. 配置

复制配置模板并编辑：

```bash
cp config.json.example config.json
```

编辑 `config.json`：

```json
{
  "email": {
    "smtp_server": "smtp.qq.com",
    "smtp_port": 465,
    "sender": "your-email@qq.com",
    "auth_code": "your-auth-code",
    "receiver": ["receiver1@example.com", "receiver2@example.com"],
    "subject_template": "【Skills日报】{date} 热门技能趋势"
  },
  "llm": {
    "provider": "gemini",
    "api_key": "your-gemini-api-key",
    "base_url": "https://generativelanguage.googleapis.com/v1beta",
    "model": "gemini-1.5-flash",
    "temperature": 0.7,
    "max_tokens": 800
  },
  "fetch": {
    "top_n": 30,
    "enable_detail_fetch": false,
    "delay_between_requests": 1.0,
    "max_retries": 3
  },
  "report": {
    "template": "huawei_report.html",
    "save_local": true,
    "send_email": true
  }
}
```

#### 配置说明

**邮件配置**：
- 使用 QQ 邮箱时，`auth_code` 是授权码（不是登录密码）
- 在 QQ 邮箱设置 → 账户 → 开启 SMTP 服务获取

**Gemini API（可选）**：
- 访问 https://ai.google.dev/ 获取免费 API Key
- 如果不配置，系统仍可使用基础分析模式运行

### 4. 运行

```bash
cd scripts
python main.py
```

---

## 📁 项目结构

```
skills-trending-daily/
├── SKILL.md                          # Skill 使用说明
├── README.md                         # 本文件
├── config.json.example               # 配置模板（需要复制并修改）
├── requirements.txt                  # Python 依赖
├── .gitignore                        # Git 忽略文件
├── scripts/                          # 核心脚本
│   ├── main.py                      # 主程序入口
│   ├── fetcher.py                   # 技能数据抓取
│   ├── analyzer.py                  # AI 分析模块
│   ├── trend_calculator.py          # 趋势计算
│   ├── email_sender.py              # 邮件发送
│   ├── generate_real_data.py        # 真实数据生成器
│   └── generate_demo.py             # 演示数据生成器
├── templates/                        # 邮件模板
│   └── huawei_report.html           # 华为风格模板
├── data/                            # 数据目录
│   └── history/                     # 历史数据存储
└── reports/                         # 生成的报告
```

---

## 🎯 使用场景

### 手动执行

```bash
# 运行完整流程（抓取 → 分析 → 趋势 → 报告 → 邮件）
python main.py

# 仅抓取数据
python main.py --fetch-only

# 仅分析已有数据
python main.py --analyze-only

# 跳过抓取（使用已有数据）
python main.py --skip-fetch

# 发送测试邮件
python main.py --send-test

# 处理指定日期
python main.py --date 2024-01-15
```

### 自动化部署

**Linux/Mac (Cron)**：

```bash
# 编辑 crontab
crontab -e

# 添加每日 9:00 执行
0 9 * * * cd /path/to/skills-trending-daily && python scripts/main.py >> logs/cron.log 2>&1
```

**Windows (任务计划程序)**：

```powershell
# 创建计划任务
schtasks /create /tn "SkillsTrendingDaily" /tr "python C:\path\to\skills-trending-daily\scripts\main.py" /sc daily /st 09:00
```

---

## 🧩 核心模块

### 1. 数据抓取 (fetcher.py)

使用 Playwright 异步抓取 skills.sh/trending 页面：

```python
from scripts.fetcher import SkillsFetcher

fetcher = SkillsFetcher()
skills = asyncio.run(fetcher.fetch_trending_skills())
```

特性：
- 动态渲染 JavaScript
- 自动重试机制
- 支持详情页抓取
- 数据保存到本地 JSON

### 2. AI 分析 (analyzer.py)

使用 Gemini API 进行智能分析：

```python
from scripts.analyzer import SkillsAnalyzer

analyzer = SkillsAnalyzer()
analyzed = analyzer.analyze_skills(skills)
```

分析内容：
- 技能分类（Development Tools / AI/ML / DevOps 等）
- 中文价值总结
- 关键特性提取
- 目标用户识别
- 使用场景分析

### 3. 趋势计算 (trend_calculator.py)

计算技能排名和安装量变化：

```python
from scripts.trend_calculator import TrendCalculator

calculator = TrendCalculator()
trends = calculator.calculate_trends(date_str="2024-01-15")
```

### 4. 邮件发送 (email_sender.py)

发送华为风格 HTML 邮件：

```python
from scripts.email_sender import EmailSender

sender = EmailSender()
sender.send_report(html_content, date_str="2024-01-15")
```

---

## 🎨 邮件模板

报告采用华为设计风格：
- **主色调**: #C7000B (华为红)
- **辅助色**: 渐变橙红
- **布局**: 卡片式设计
- **响应式**: 适配邮件客户端

### 报告包含章节

1. **今日概览** - 统计摘要
2. **🚀 CI/CD Pipeline 专题分析** - 高星 DevOps 工具深度洞察
3. **🔥 新星技能** - 首次上榜技能
4. **↑ 上升最快** - 排名上升技能
5. **⭐ 热门技能** - 安装增长 >20%
6. **📊 TOP 30 技能榜单** - 完整排行榜

每个技能卡片包含：
- 排名和技能名称（可点击链接到 skills.sh 详情页）
- 分类标签和趋势标识
- 详细描述
- AI 深度洞察
- 标签和使用场景

---

## 🔧 配置详情

### 邮件配置

| 字段 | 说明 | 示例 |
|------|------|------|
| smtp_server | SMTP 服务器 | smtp.qq.com |
| smtp_port | SMTP 端口 | 465 (SSL) / 587 (TLS) |
| sender | 发件人邮箱 | your@qq.com |
| auth_code | 授权码（不是密码） | xxxxxxx |
| receiver | 收件人列表 | ["a@qq.com", "b@huawei.com"] |

### LLM 配置（可选）

| 字段 | 说明 | 示例 |
|------|------|------|
| provider | 提供商 | gemini / openai |
| api_key | API 密钥 | your-api-key |
| model | 模型名称 | gemini-1.5-flash |
| temperature | 温度参数 | 0.7 |

---

## 📝 数据来源

- **网站**: https://skills.sh/trending
- **更新频率**: 实时
- **数据类型**: 真实技能排行（Top 100）
- **链接格式**: `https://skills.sh/{owner}/{repo}/{skill_name}`

---

## 🤝 贡献指南

欢迎提交 Issue 和 PR！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 🙏 致谢

- [skills.sh](https://skills.sh) - 开放的 Agent Skills 生态系统
- [Playwright](https://playwright.dev) - 强大的浏览器自动化工具
- [Jinja2](https://jinja.palletsprojects.com) - 强大的 Python 模板引擎

---

## 📞 联系方式

如有问题或建议，欢迎通过以下方式联系：

- 提交 [Issue](https://github.com/yourusername/skills-trending-daily/issues)
- 发送邮件至: your-email@example.com

---

<p align="center">
  Made with ❤️ for the AI Agent Community
</p>
