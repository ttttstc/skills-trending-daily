#!/usr/bin/env python3
"""
演示数据生成器 - 用于测试邮件效果
生成模拟的技能趋势数据
"""

import json
import random
from datetime import datetime
from pathlib import Path

# CI/CD Pipeline 专题技能（高星推荐）
CICD_SKILLS = [
    {
        "name": "github-actions-workflow",
        "description": "Create, validate, and optimize GitHub Actions workflows. Supports CI/CD pipeline design, matrix builds, caching strategies, and reusable workflows. Includes best practices for security and performance.",
        "installs": "28.5k",
        "url": "https://skills.sh/devops/github-actions-workflow",
        "author": "devops-team",
        "tags": ["CI/CD", "GitHub", "Automation"],
        "insights": "GitHub Actions 是目前最流行的 CI/CD 工具之一。该技能帮助开发者设计高效的流水线，支持矩阵构建和缓存优化，可显著提升构建速度。特别适合开源项目和企业级应用。"
    },
    {
        "name": "jenkins-pipeline-as-code",
        "description": "Write Jenkins pipelines using Declarative and Scripted syntax. Features include multi-branch pipelines, shared libraries, Blue Ocean integration, and Kubernetes agents support.",
        "installs": "22.3k",
        "url": "https://skills.sh/devops/jenkins-pipeline",
        "author": "jenkins-expert",
        "tags": ["Jenkins", "Pipeline", "Groovy"],
        "insights": "Jenkins Pipeline as Code 是传统企业 CI/CD 的首选方案。通过代码化配置，实现版本控制和可重复性。支持多分支流水线和共享库，适合大型团队协作。"
    },
    {
        "name": "gitlab-ci-optimizer",
        "description": "Optimize GitLab CI/CD pipelines with intelligent caching, parallel job execution, and resource management. Includes CI linting, security scanning integration, and deployment strategies.",
        "installs": "18.7k",
        "url": "https://skills.sh/devops/gitlab-ci-optimizer",
        "author": "gitlab-guru",
        "tags": ["GitLab", "CI/CD", "DevOps"],
        "insights": "GitLab CI 与代码仓库深度集成，提供一站式 DevOps 体验。该技能专注于流水线优化，通过智能缓存和并行执行，可将构建时间缩短 50% 以上。"
    },
    {
        "name": "argo-cd-gitops",
        "description": "Implement GitOps workflows with Argo CD for Kubernetes. Features declarative application definitions, automated sync, rollback capabilities, and multi-cluster management.",
        "installs": "15.9k",
        "url": "https://skills.sh/k8s/argo-cd-gitops",
        "author": "k8s-expert",
        "tags": ["GitOps", "ArgoCD", "Kubernetes"],
        "insights": "Argo CD 是云原生时代的事实标准 GitOps 工具。通过声明式配置实现自动化部署，支持多集群管理和自动回滚，极大提升了 Kubernetes 应用发布的可靠性和可观测性。"
    },
    {
        "name": "docker-buildkit-advanced",
        "description": "Advanced Docker builds with BuildKit features. Includes multi-stage builds, BuildKit secrets, SSH forwarding, cache mounts, and cross-platform image building.",
        "installs": "14.2k",
        "url": "https://skills.sh/docker/buildkit-advanced",
        "author": "docker-pro",
        "tags": ["Docker", "BuildKit", "Container"],
        "insights": "BuildKit 是下一代 Docker 构建引擎，提供更快的构建速度和高级功能。支持多阶段构建、缓存挂载和跨平台构建，是现代化容器化工作流的核心技术。"
    },
    {
        "name": "tekton-pipelines",
        "description": "Cloud-native CI/CD with Tekton. Build, test, and deploy across multiple platforms using Kubernetes-native pipeline resources. Includes reusable tasks and custom resource definitions.",
        "installs": "11.8k",
        "url": "https://skills.sh/k8s/tekton-pipelines",
        "author": "tekton-team",
        "tags": ["Tekton", "Kubernetes", "Cloud-Native"],
        "insights": "Tekton 是 Kubernetes 原生的 CI/CD 框架，完全使用 CRD 实现。其模块化的 Task 和 Pipeline 设计，使得在云原生环境中构建复杂的工作流变得简单且可扩展。"
    }
]

# 常规技能数据
DEMO_SKILLS = [
    {
        "name": "youtube-downloader",
        "description": "Download YouTube videos with customizable quality and format options. Supports various quality settings (best, 1080p, 720p, 480p, 360p), multiple formats (mp4, webm, mkv), and audio-only downloads as MP3.",
        "installs": "15.2k",
        "url": "https://skills.sh/softaworks/youtube-downloader",
        "author": "softaworks"
    },
    {
        "name": "obsidian-markdown",
        "description": "Create and edit Obsidian Flavored Markdown with wikilinks, embeds, callouts, properties, and other Obsidian-specific syntax. Use when working with .md files in Obsidian.",
        "installs": "12.8k",
        "url": "https://skills.sh/softaworks/obsidian-markdown",
        "author": "softaworks"
    },
    {
        "name": "json-canvas",
        "description": "Create and edit JSON Canvas files (.canvas) with nodes, edges, groups, and connections. Use when working with .canvas files, creating visual canvases, mind maps, flowcharts.",
        "installs": "11.5k",
        "url": "https://skills.sh/softaworks/json-canvas",
        "author": "softaworks"
    },
    {
        "name": "auth-patterns",
        "description": "Authentication and authorization patterns for Next.js applications using NextAuth.js. Covers middleware auth, protected routes, session management, JWT, and login flows.",
        "installs": "10.3k",
        "url": "https://skills.sh/softaworks/auth-patterns",
        "author": "softaworks"
    },
    {
        "name": "server-components",
        "description": "React Server Components best practices and patterns for Next.js. Covers when to use server vs client components, data fetching, RSC patterns, and component composition.",
        "installs": "9.7k",
        "url": "https://skills.sh/softaworks/server-components",
        "author": "softaworks"
    },
    {
        "name": "route-handlers",
        "description": "Build REST APIs and handle HTTP requests in Next.js App Router. Covers API routes, request handling, streaming responses, and best practices for Next.js API development.",
        "installs": "8.9k",
        "url": "https://skills.sh/softaworks/route-handlers",
        "author": "softaworks"
    },
    {
        "name": "server-actions",
        "description": "Server Actions for form handling and data mutations in Next.js. Covers form submissions, useFormState, useFormStatus, revalidatePath, and revalidateTag patterns.",
        "installs": "8.2k",
        "url": "https://skills.sh/softaworks/server-actions",
        "author": "softaworks"
    },
    {
        "name": "app-router",
        "description": "Next.js App Router fundamentals including file conventions, layouts, loading states, error boundaries, dynamic routes, and route organization patterns.",
        "installs": "7.6k",
        "url": "https://skills.sh/softaworks/app-router",
        "author": "softaworks"
    },
    {
        "name": "xlsx",
        "description": "Comprehensive spreadsheet creation, editing, and analysis with support for formulas, formatting, data analysis, and visualization. Works with .xlsx, .xlsm, .csv, .tsv files.",
        "installs": "7.1k",
        "url": "https://skills.sh/softaworks/xlsx",
        "author": "softaworks"
    },
    {
        "name": "webapp-testing",
        "description": "Toolkit for interacting with and testing local web applications using Playwright. Supports verifying frontend functionality, debugging UI, capturing screenshots, and viewing browser logs.",
        "installs": "6.8k",
        "url": "https://skills.sh/softaworks/webapp-testing",
        "author": "softaworks"
    },
    {
        "name": "theme-factory",
        "description": "Toolkit for styling artifacts with pre-set themes. Apply professional color schemes and fonts to slides, documents, reports, and HTML landing pages.",
        "installs": "6.3k",
        "url": "https://skills.sh/softaworks/theme-factory",
        "author": "softaworks"
    },
    {
        "name": "slack-gif-creator",
        "description": "Create animated GIFs optimized for Slack with validators for size constraints and composable animation primitives. Perfect for Slack emoji animations.",
        "installs": "5.9k",
        "url": "https://skills.sh/softaworks/slack-gif-creator",
        "author": "softaworks"
    },
    {
        "name": "raffle-winner-picker",
        "description": "Pick random winners from lists, spreadsheets, or Google Sheets for giveaways, raffles, and contests. Ensures fair, unbiased selection with transparency.",
        "installs": "5.5k",
        "url": "https://skills.sh/softaworks/raffle-winner-picker",
        "author": "softaworks"
    },
    {
        "name": "skill-creator",
        "description": "Guide for creating effective skills. Use when users want to create new skills or update existing skills that extend Claude's capabilities.",
        "installs": "5.2k",
        "url": "https://skills.sh/softaworks/skill-creator",
        "author": "softaworks"
    },
    {
        "name": "pptx",
        "description": "Presentation creation, editing, and analysis. Create new presentations, modify content, work with layouts, add comments and speaker notes.",
        "installs": "4.8k",
        "url": "https://skills.sh/softaworks/pptx",
        "author": "softaworks"
    },
    {
        "name": "pdf",
        "description": "Comprehensive PDF manipulation toolkit for extracting text and tables, creating new PDFs, merging/splitting documents, and handling forms.",
        "installs": "4.5k",
        "url": "https://skills.sh/softaworks/pdf",
        "author": "softaworks"
    },
    {
        "name": "mcp-builder",
        "description": "Guide for creating high-quality MCP servers that enable LLMs to interact with external services through well-designed tools.",
        "installs": "4.2k",
        "url": "https://skills.sh/softaworks/mcp-builder",
        "author": "softaworks"
    },
    {
        "name": "meeting-insights-analyzer",
        "description": "Analyze meeting transcripts to uncover behavioral patterns, communication insights, and actionable feedback for professionals.",
        "installs": "3.9k",
        "url": "https://skills.sh/softaworks/meeting-insights-analyzer",
        "author": "softaworks"
    },
    {
        "name": "lead-research-assistant",
        "description": "Identify high-quality leads for your product or service by analyzing your business and searching for target companies.",
        "installs": "3.6k",
        "url": "https://skills.sh/softaworks/lead-research-assistant",
        "author": "softaworks"
    },
    {
        "name": "skill-share",
        "description": "A skill that creates new Claude skills and automatically shares them on Slack using Rube for seamless team collaboration.",
        "installs": "3.3k",
        "url": "https://skills.sh/softaworks/skill-share",
        "author": "softaworks"
    },
    {
        "name": "invoice-organizer",
        "description": "Automatically organizes invoices and receipts for tax preparation by reading files, extracting information, and sorting into folders.",
        "installs": "3.0k",
        "url": "https://skills.sh/softaworks/invoice-organizer",
        "author": "softaworks"
    },
    {
        "name": "internal-comms",
        "description": "Resources for writing internal communications including status reports, leadership updates, company newsletters, FAQs, incident reports.",
        "installs": "2.8k",
        "url": "https://skills.sh/softaworks/internal-comms",
        "author": "softaworks"
    },
    {
        "name": "image-enhancer",
        "description": "Improves image quality, especially screenshots, by enhancing resolution, sharpness, and clarity for presentations and documentation.",
        "installs": "2.5k",
        "url": "https://skills.sh/softaworks/image-enhancer",
        "author": "softaworks"
    },
    {
        "name": "domain-name-brainstormer",
        "description": "Generates creative domain name ideas for your project and checks availability across multiple TLDs (.com, .io, .dev, .ai).",
        "installs": "2.3k",
        "url": "https://skills.sh/softaworks/domain-name-brainstormer",
        "author": "softaworks"
    },
    {
        "name": "developer-growth-analysis",
        "description": "Analyzes recent Claude Code chat history to identify coding patterns, development gaps, and curates relevant learning resources.",
        "installs": "2.1k",
        "url": "https://skills.sh/softaworks/developer-growth-analysis",
        "author": "softaworks"
    },
    {
        "name": "docx",
        "description": "Comprehensive document creation, editing, and analysis with support for tracked changes, comments, formatting preservation.",
        "installs": "1.9k",
        "url": "https://skills.sh/softaworks/docx",
        "author": "softaworks"
    },
    {
        "name": "file-organizer",
        "description": "Intelligently organizes files and folders by understanding context, finding duplicates, suggesting better structures.",
        "installs": "1.7k",
        "url": "https://skills.sh/softaworks/file-organizer",
        "author": "softaworks"
    },
    {
        "name": "content-research-writer",
        "description": "Assists in writing high-quality content by conducting research, adding citations, improving hooks, iterating on outlines.",
        "installs": "1.5k",
        "url": "https://skills.sh/softaworks/content-research-writer",
        "author": "softaworks"
    },
    {
        "name": "competitive-ads-extractor",
        "description": "Extracts and analyzes competitors' ads from ad libraries to understand what messaging and creative approaches are working.",
        "installs": "1.3k",
        "url": "https://skills.sh/softaworks/competitive-ads-extractor",
        "author": "softaworks"
    },
    {
        "name": "brand-guidelines",
        "description": "Applies Anthropic's official brand colors and typography to any artifact that may benefit from having Anthropic's look-and-feel.",
        "installs": "1.1k",
        "url": "https://skills.sh/softaworks/brand-guidelines",
        "author": "softaworks"
    }
]

def generate_cicd_skills(date_str=None):
    """生成 CI/CD Pipeline 专题技能数据"""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    cicd_skills = []
    for i, skill in enumerate(CICD_SKILLS, 1):
        skill_data = skill.copy()
        skill_data["rank"] = i
        skill_data["category"] = "DevOps"
        skill_data["previous_rank"] = max(1, i + random.randint(-2, 3))
        skill_data["rank_change"] = skill_data["previous_rank"] - i
        skill_data["install_growth"] = round(random.uniform(15, 45), 1)
        skill_data["trend_status"] = "↑ Rising" if skill_data["rank_change"] > 0 else "→ Stable"
        skill_data["is_new"] = random.random() < 0.10
        skill_data["is_hot"] = skill_data["install_growth"] > 25
        skill_data["ai_summary"] = skill.get("insights", f"{skill['name']} 是 CI/CD 领域的热门工具")
        skill_data["key_features"] = skill.get("tags", ["CI/CD", "Automation", "DevOps"])
        skill_data["target_audience"] = "DevOps 工程师、后端开发者"
        skill_data["use_cases"] = ["持续集成", "持续部署", "自动化测试"]
        
        cicd_skills.append(skill_data)
    
    # 保存 CI/CD 专题数据
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / "data" / "history"
    data_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = data_dir / f"{date_str}_cicd.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            "date": date_str,
            "type": "CI/CD Pipeline 专题",
            "total": len(cicd_skills),
            "skills": cicd_skills
        }, f, ensure_ascii=False, indent=2)
    
    print(f"✓ CI/CD 专题数据已生成: {output_file}")
    return cicd_skills

def generate_demo_data(date_str=None):
    """生成演示数据"""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 生成 CI/CD 专题数据
    cicd_skills = generate_cicd_skills(date_str)
    
    # 随机排序并添加排名
    skills = []
    shuffled = DEMO_SKILLS.copy()
    random.shuffle(shuffled)
    
    for i, skill in enumerate(shuffled, 1):
        skill_data = skill.copy()
        skill_data["rank"] = i
        # 随机添加趋势数据
        skill_data["previous_rank"] = max(1, i + random.randint(-5, 5))
        skill_data["rank_change"] = skill_data["previous_rank"] - i
        skill_data["install_growth"] = round(random.uniform(-10, 35), 1)
        skill_data["trend_status"] = random.choice(["↑ Rising", "↓ Falling", "→ Stable"])
        skill_data["is_new"] = random.random() < 0.15  # 15% 概率是新技能
        skill_data["is_hot"] = skill_data["install_growth"] > 20
        
        # 添加基础分析数据
        categories = ["Development Tools", "AI/ML", "DevOps", "Frontend", "Backend", "Documentation", "Utilities"]
        skill_data["category"] = random.choice(categories)
        skill_data["ai_summary"] = f"{skill['name']} 是一个{skill_data['category']}类工具，{skill['description'][:60]}..."
        skill_data["key_features"] = ["自动化工作流", "提升开发效率", "简化复杂任务"]
        skill_data["target_audience"] = "开发者"
        skill_data["use_cases"] = ["日常开发", "项目管理"]
        
        skills.append(skill_data)
    
    # 保存数据
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / "data" / "history"
    data_dir.mkdir(parents=True, exist_ok=True)
    
    output_data = {
        "date": date_str,
        "fetch_time": datetime.now().isoformat(),
        "total": len(skills),
        "skills": skills
    }
    
    output_file = data_dir / f"{date_str}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 演示数据已生成: {output_file}")
    return skills, cicd_skills

if __name__ == "__main__":
    skills, cicd_skills = generate_demo_data()
    print(f"\n生成了 {len(skills)} 个常规技能 + {len(cicd_skills)} 个 CI/CD 专题技能")
