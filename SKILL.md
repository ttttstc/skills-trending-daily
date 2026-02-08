---
name: skills-trending-daily
description: 自动化技能趋势追踪系统。每天从 skills.sh/trending 获取最新技能排行榜，使用 Gemini API 进行智能分析和分类（默认使用 gemini-1.5-flash 模型），计算排名变化趋势，并生成华为风格的 HTML 邮件报告。

⚠️ 使用前提：需要在 config.json 中配置 Gemini API Key（https://ai.google.dev/ 免费获取）。如果不配置，系统仍可运行但只能使用基础分析模式（无 AI 深度洞察）。

Use when user wants to track skill trends, analyze popular skills, generate daily reports, or monitor emerging technologies with AI-powered insights.
---

# Skills Trending Daily

## Overview

一个完整的自动化技能趋势追踪系统，帮助开发者：
- 快速了解哪些技能值得学习
- 捕捉新兴技术框架和工具的崛起
- 通过 AI 智能总结理解每个技能的价值
- 自动化每日推送，无需手动查看网站

## When to Use This Skill

Use this skill when:
- 需要获取 skills.sh 的最新热门技能排行
- 想要分析技能趋势和分类
- 需要生成专业的趋势报告邮件
- 设置每日自动化的技能监控
- 对比历史数据计算趋势变化

## Core Features

1. **排行榜抓取** - 使用 Playwright 动态渲染获取 Top 100 技能排行
2. **详情抓取** - 深度抓取热门技能的详细信息
3. **AI 分析** - 使用 LLM 自动总结、分类、提取价值
4. **趋势计算** - 计算排名变化、安装量变化
5. **邮件报告** - 生成专业华为风格 HTML 邮件，支持点击跳转

## Quick Start

### 1. Configuration

⚠️ **重要提示**: 本 Skill 默认使用 **Gemini API** 进行 AI 深度分析。

First, configure your settings in `config.json`:

```json
{
  "email": {
    "smtp_server": "smtp.qq.com",
    "smtp_port": 465,
    "sender": "your-email@qq.com",
    "auth_code": "your-auth-code",
    "receiver": "receiver@example.com"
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
    "top_n": 50,
    "enable_detail_fetch": true
  }
}
```

#### 💡 关于 Gemini API Key

- **获取方式**: 访问 https://ai.google.dev/ 免费获取 API Key
- **默认模型**: `gemini-1.5-flash` (免费且速度快)
- **安装依赖**: `pip install google-generativeai`

#### ⚠️ 未配置 API Key 时的行为

如果不配置 Gemini API Key，系统仍然可以运行，但：
- ❌ 无法使用 AI 深度分析功能
- ✅ 只能使用基础分析（基于关键词匹配的分类和简单描述）
- ✅ 其他功能（抓取、趋势计算、邮件发送）不受影响

系统会在运行时提示你配置 API Key。

### 2. Run Daily Report

```bash
cd scripts
python main.py
```

### 3. Check Results

Reports are saved to:
- `data/history/` - Historical data (JSON)
- `reports/` - Generated HTML reports
- Email sent automatically (if configured)

## File Structure

```
skills-trending-daily/
├── SKILL.md                          # This file
├── config.json.example               # Configuration template
├── requirements.txt                  # Python dependencies
├── scripts/
│   ├── main.py                      # Main entry point
│   ├── fetcher.py                   # Skills data fetcher
│   ├── analyzer.py                  # LLM analysis module
│   ├── trend_calculator.py          # Trend calculation
│   └── email_sender.py              # Email sending module
├── templates/
│   └── huawei_report.html           # Huawei-style email template
├── data/
│   └── history/                     # Historical data storage
└── reports/                         # Generated reports
```

## Workflow

### Manual Execution

1. **Fetch Data**: `python scripts/fetcher.py`
   - Scrapes skills.sh/trending using Playwright
   - Saves raw data to `data/history/YYYY-MM-DD.json`

2. **Analyze**: `python scripts/analyzer.py`
   - Loads historical data
   - Uses LLM to analyze and categorize skills
   - Generates insights for each skill

3. **Calculate Trends**: `python scripts/trend_calculator.py`
   - Compares current vs previous day data
   - Calculates rank changes, install growth
   - Identifies rising/falling skills

4. **Generate Report**: `python scripts/main.py`
   - Renders HTML with Jinja2 template
   - Sends email (if configured)
   - Saves report to `reports/`

### Automated Daily Execution

Set up a cron job (Linux/Mac) or Task Scheduler (Windows):

```bash
# Daily at 9:00 AM
0 9 * * * cd /path/to/skills-trending-daily && python scripts/main.py
```

## AI Analysis Categories

The LLM categorizes skills into:
- **Development Tools** - IDE extensions, debuggers, linters
- **AI/ML** - Machine learning, AI assistants, model tools
- **DevOps** - CI/CD, deployment, infrastructure
- **Frontend** - UI frameworks, CSS tools, React/Vue
- **Backend** - APIs, databases, server frameworks
- **Documentation** - Note-taking, diagramming, writing
- **Utilities** - General productivity tools

## Trend Indicators

- **↑ Rising** - Rank improved by 5+ positions
- **↓ Falling** - Rank dropped by 5+ positions
- **→ Stable** - Rank change within ±4 positions
- **🔥 New** - First appearance in top 50
- **⭐ Hot** - Install growth > 20%

## Huawei Design System

The email template follows Huawei's visual guidelines:
- Primary color: #C7000B (Huawei Red)
- Clean, minimalist design
- Professional typography
- Card-based layout
- Responsive formatting

## Configuration Reference

See `config.json.example` for all available options:
- Email settings (SMTP, sender, receiver)
- LLM API configuration
- Fetch parameters (top N, detail level)
- Report customization

## Troubleshooting

### Playwright Installation
```bash
pip install playwright
playwright install chromium
```

### Email Sending Issues
- Verify SMTP settings
- Check auth code (not password for QQ/163)
- Ensure receiver email is valid

### LLM API Errors
- **Gemini API Key 无效**: 访问 https://ai.google.dev/ 重新获取
- **未安装依赖**: 运行 `pip install google-generativeai`
- **基础分析模式**: 如果不想使用 AI 分析，可以直接留空 api_key，系统会自动降级

### 不配置 Gemini API 时的提示
如果看到以下提示，说明正在使用基础分析模式：
```
⚠️  未配置 Gemini API Key，使用基础分析模式

如需启用 AI 深度分析功能，请：
1. 访问 https://ai.google.dev/ 获取 API Key
2. 在 config.json 中配置...
```
这是正常行为，系统仍然可以生成报告。

## Dependencies

- Python 3.8+
- playwright - Web scraping
- jinja2 - Template rendering
- openai or compatible LLM client
- smtplib - Email sending

## Data Storage

Historical data is stored in `data/history/` as JSON files:
- Format: `YYYY-MM-DD.json`
- Contains: Full skill data + analysis results
- Used for: Trend calculation and comparison

## Customization

### Modify Email Template
Edit `templates/huawei_report.html`:
- Change colors in CSS
- Adjust layout structure
- Add custom sections

### Adjust Analysis Prompt
Edit `scripts/analyzer.py`:
- Customize LLM prompts
- Change category definitions
- Add custom insights

### Change Schedule
Modify cron job or Task Scheduler:
- Adjust frequency (daily/weekly)
- Change execution time
- Add retry logic
