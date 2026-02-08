#!/usr/bin/env python3
"""
Skills Trending Daily - 主程序

自动化技能趋势追踪系统的主入口点。
协调数据抓取、AI分析、趋势计算和邮件报告发送。
"""

import argparse
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# 添加脚本目录到路径
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))

from fetcher import SkillsFetcher
from analyzer import SkillsAnalyzer
from trend_calculator import TrendCalculator
from email_sender import EmailSender


class SkillsTrendingDaily:
    """技能趋势日报主控制器"""
    
    def __init__(self, config_path=None):
        self.config_path = config_path or Path(__file__).parent.parent / "config.json"
        self.config = self._load_config()
        
        # 初始化目录
        self.base_dir = Path(__file__).parent.parent
        self.data_dir = self.base_dir / "data" / "history"
        self.reports_dir = self.base_dir / "reports"
        self.templates_dir = self.base_dir / "templates"
        
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化组件
        self.fetcher = None
        self.analyzer = None
        self.trend_calculator = None
        self.email_sender = None
        
    def _load_config(self):
        """加载配置文件"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载配置失败: {e}")
        
        logger.warning("使用默认配置")
        return {
            "fetch": {"top_n": 50},
            "report": {"save_local": True, "send_email": False},
            "llm": {"provider": "gemini", "api_key": ""}
        }
    
    def _check_configuration(self):
        """检查配置并给出提示"""
        llm_config = self.config.get("llm", {})
        api_key = llm_config.get("api_key", "")
        
        if not api_key:
            logger.warning("""
⚠️  未配置 Gemini API Key

当前将使用基础分析模式（基于关键词匹配），报告仍然可以生成。

如需启用 AI 深度分析功能，请：
1. 访问 https://ai.google.dev/ 获取免费 API Key
2. 编辑 config.json，添加：
   {
     "llm": {
       "provider": "gemini",
       "api_key": "your-gemini-api-key",
       "model": "gemini-1.5-flash"
     }
   }
3. 安装依赖：pip install google-generativeai
""")
        else:
            provider = llm_config.get("provider", "gemini")
            model = llm_config.get("model", "gemini-1.5-flash")
            logger.info(f"✓ 已配置 LLM: {provider} / {model}")
    
    def run_full_workflow(self, date_str=None, skip_fetch=False, skip_analyze=False):
        """
        运行完整工作流程
        
        Args:
            date_str: 日期字符串 (YYYY-MM-DD)，默认为今天
            skip_fetch: 跳过数据抓取
            skip_analyze: 跳过 AI 分析
            
        Returns:
            bool: 是否成功
        """
        start_time = time.time()
        
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        logger.info(f"开始执行 Skills Trending Daily - {date_str}")
        logger.info("=" * 60)
        
        # 检查配置
        self._check_configuration()
        
        try:
            # 步骤 1: 抓取数据
            if not skip_fetch:
                logger.info("\n[步骤 1/5] 抓取技能数据...")
                skills = self._fetch_data(date_str)
                if not skills:
                    logger.error("数据抓取失败，终止流程")
                    return False
            else:
                logger.info("\n[步骤 1/5] 跳过数据抓取")
                skills = self._load_existing_data(date_str)
                if not skills:
                    logger.error("无法加载现有数据")
                    return False
            
            # 步骤 2: AI 分析
            if not skip_analyze:
                logger.info("\n[步骤 2/5] AI 智能分析...")
                skills = self._analyze_skills(skills)
            else:
                logger.info("\n[步骤 2/5] 跳过 AI 分析")
            
            # 步骤 3: 计算趋势
            logger.info("\n[步骤 3/5] 计算趋势变化...")
            trend_data = self._calculate_trends(date_str)
            
            # 步骤 4: 生成报告
            logger.info("\n[步骤 4/5] 生成 HTML 报告...")
            report_path = self._generate_report(trend_data, date_str)
            
            # 步骤 5: 发送邮件
            logger.info("\n[步骤 5/5] 发送邮件报告...")
            self._send_email_report(report_path, trend_data, date_str)
            
            # 完成统计
            elapsed = time.time() - start_time
            logger.info("\n" + "=" * 60)
            logger.info(f"✅ 执行完成！总耗时: {elapsed:.1f} 秒")
            logger.info(f"📊 报告保存: {report_path}")
            
            return True
            
        except Exception as e:
            logger.error(f"\n❌ 执行失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    def _fetch_data(self, date_str):
        """抓取数据"""
        try:
            import asyncio
            self.fetcher = SkillsFetcher(self.config_path)
            skills = asyncio.run(self.fetcher.fetch_trending_skills(date_str))
            logger.info(f"✓ 成功抓取 {len(skills)} 个技能")
            return skills
        except Exception as e:
            logger.error(f"抓取失败: {e}")
            return None
    
    def _load_existing_data(self, date_str):
        """加载已有数据"""
        data_file = self.data_dir / f"{date_str}.json"
        if data_file.exists():
            with open(data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("skills", [])
        return None
    
    def _analyze_skills(self, skills):
        """分析技能"""
        try:
            self.analyzer = SkillsAnalyzer(self.config_path)
            analyzed = self.analyzer.analyze_skills(skills, batch_size=5, delay=1.0)
            
            # 保存分析结果
            date_str = datetime.now().strftime("%Y-%m-%d")
            self.analyzer.save_analysis(analyzed, date_str)
            
            logger.info(f"✓ 完成 {len(analyzed)} 个技能的分析")
            return analyzed
        except Exception as e:
            logger.error(f"分析失败: {e}")
            return skills  # 返回原始数据
    
    def _calculate_trends(self, date_str):
        """计算趋势"""
        try:
            self.trend_calculator = TrendCalculator(self.data_dir)
            trend_data = self.trend_calculator.calculate_trends(date_str)
            
            # 保存趋势数据
            self.trend_calculator.save_trend_data(trend_data, date_str)
            
            stats = trend_data.get("stats", {})
            logger.info(f"✓ 趋势计算完成:")
            logger.info(f"  - 总技能: {stats.get('total', 0)}")
            logger.info(f"  - 新星: {stats.get('new_count', 0)}")
            logger.info(f"  - 上升: {stats.get('rising_count', 0)}")
            logger.info(f"  - 热门: {stats.get('hot_count', 0)}")
            
            return trend_data
        except Exception as e:
            logger.error(f"趋势计算失败: {e}")
            # 返回基本数据结构
            return {
                "date": date_str,
                "stats": {"total": 0, "new_count": 0, "rising_count": 0, "hot_count": 0},
                "skills": [],
                "new_skills": [],
                "rising_skills": [],
                "hot_skills": []
            }
    
    def _load_cicd_data(self, date_str):
        """加载 CI/CD 专题数据"""
        cicd_file = self.data_dir / f"{date_str}_cicd.json"
        if cicd_file.exists():
            try:
                with open(cicd_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get("skills", [])
            except Exception as e:
                logger.warning(f"加载 CI/CD 数据失败: {e}")
        return []
    
    def _generate_report(self, trend_data, date_str):
        """生成报告"""
        from jinja2 import Template
        
        # 加载模板
        template_path = self.templates_dir / "huawei_report.html"
        if not template_path.exists():
            logger.error(f"模板文件不存在: {template_path}")
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            template = Template(f.read())
        
        # 加载 CI/CD 专题数据
        cicd_skills = self._load_cicd_data(date_str)
        if cicd_skills:
            logger.info(f"✓ 加载 CI/CD 专题数据: {len(cicd_skills)} 个技能")
        
        # 渲染模板
        html_output = template.render(
            date=date_str,
            stats=trend_data.get("stats", {}),
            skills=trend_data.get("skills", []),
            new_skills=trend_data.get("new_skills", []),
            rising_skills=trend_data.get("rising_skills", []),
            hot_skills=trend_data.get("hot_skills", []),
            cicd_skills=cicd_skills
        )
        
        # 保存报告
        report_path = self.reports_dir / f"report_{date_str}.html"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_output)
        
        logger.info(f"✓ 报告已生成: {report_path}")
        return report_path
    
    def _send_email_report(self, report_path, trend_data, date_str):
        """发送邮件报告"""
        report_config = self.config.get("report", {})
        
        if not report_config.get("send_email", False):
            logger.info("邮件发送已禁用（配置中设置 send_email: false）")
            return
        
        try:
            # 读取 HTML 内容
            with open(report_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # 发送邮件
            self.email_sender = EmailSender(self.config_path)
            success = self.email_sender.send_report(
                html_content,
                date_str=date_str,
                stats=trend_data.get("stats", {})
            )
            
            if success:
                logger.info("✓ 邮件发送成功")
            else:
                logger.warning("✗ 邮件发送失败")
                
        except Exception as e:
            logger.error(f"发送邮件失败: {e}")
    
    def fetch_only(self, date_str=None):
        """仅抓取数据"""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        logger.info(f"仅抓取数据模式 - {date_str}")
        skills = self._fetch_data(date_str)
        
        if skills:
            logger.info(f"✓ 成功抓取 {len(skills)} 个技能")
            return True
        return False
    
    def analyze_only(self, date_str=None):
        """仅分析现有数据"""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        logger.info(f"仅分析模式 - {date_str}")
        
        skills = self._load_existing_data(date_str)
        if not skills:
            logger.error("没有找到可分析的数据")
            return False
        
        analyzed = self._analyze_skills(skills)
        logger.info(f"✓ 分析完成")
        return True
    
    def send_test_email(self):
        """发送测试邮件"""
        logger.info("发送测试邮件...")
        
        try:
            self.email_sender = EmailSender(self.config_path)
            success = self.email_sender.send_test_email()
            
            if success:
                logger.info("✓ 测试邮件发送成功")
            else:
                logger.error("✗ 测试邮件发送失败")
            
            return success
        except Exception as e:
            logger.error(f"发送测试邮件失败: {e}")
            return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Skills Trending Daily - 技能趋势日报系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 运行完整流程（今天）
  python main.py
  
  # 抓取指定日期的数据
  python main.py --fetch-only --date 2024-01-15
  
  # 仅分析已有数据
  python main.py --analyze-only
  
  # 发送测试邮件
  python main.py --send-test
  
  # 跳过抓取，使用已有数据运行完整流程
  python main.py --skip-fetch
        """
    )
    
    parser.add_argument(
        "--date",
        help="指定日期 (YYYY-MM-DD)，默认为今天"
    )
    
    parser.add_argument(
        "--config",
        default=None,
        help="配置文件路径 (默认: ../config.json)"
    )
    
    parser.add_argument(
        "--fetch-only",
        action="store_true",
        help="仅抓取数据"
    )
    
    parser.add_argument(
        "--analyze-only",
        action="store_true",
        help="仅分析已有数据"
    )
    
    parser.add_argument(
        "--skip-fetch",
        action="store_true",
        help="跳过数据抓取（使用已有数据）"
    )
    
    parser.add_argument(
        "--skip-analyze",
        action="store_true",
        help="跳过 AI 分析"
    )
    
    parser.add_argument(
        "--send-test",
        action="store_true",
        help="发送测试邮件"
    )
    
    args = parser.parse_args()
    
    # 初始化主控制器
    app = SkillsTrendingDaily(args.config)
    
    # 执行相应操作
    if args.send_test:
        success = app.send_test_email()
        sys.exit(0 if success else 1)
    
    elif args.fetch_only:
        success = app.fetch_only(args.date)
        sys.exit(0 if success else 1)
    
    elif args.analyze_only:
        success = app.analyze_only(args.date)
        sys.exit(0 if success else 1)
    
    else:
        # 运行完整流程
        success = app.run_full_workflow(
            date_str=args.date,
            skip_fetch=args.skip_fetch,
            skip_analyze=args.skip_analyze
        )
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
