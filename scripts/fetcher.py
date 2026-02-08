import asyncio
import json
import os
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SkillsFetcher:
    def __init__(self, config_path=None):
        self.config = self._load_config(config_path)
        self.data_dir = Path(__file__).parent.parent / "data" / "history"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    def _load_config(self, config_path):
        """加载配置文件"""
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config.json"
        
        default_config = {
            "fetch": {
                "top_n": 50,
                "enable_detail_fetch": False,
                "delay_between_requests": 1.0,
                "max_retries": 3
            }
        }
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 合并默认配置
                    default_config["fetch"].update(config.get("fetch", {}))
                    return default_config
            except Exception as e:
                logger.error(f"加载配置失败: {e}")
        
        return default_config
    
    async def fetch_trending_skills(self, date_str=None):
        """
        抓取技能排行榜数据
        
        Args:
            date_str: 日期字符串 (YYYY-MM-DD)，默认为今天
            
        Returns:
            list: 技能数据列表
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
            
        # 检查是否已存在今日数据
        output_file = self.data_dir / f"{date_str}.json"
        if output_file.exists():
            logger.info(f"发现已存在的今日数据: {output_file}")
            with open(output_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        
        skills = []
        fetch_config = self.config.get("fetch", {})
        top_n = fetch_config.get("top_n", 50)
        enable_detail = fetch_config.get("enable_detail_fetch", False)
        max_retries = fetch_config.get("max_retries", 3)
        
        for attempt in range(max_retries):
            try:
                logger.info(f"开始抓取技能数据 (尝试 {attempt + 1}/{max_retries})...")
                
                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=True)
                    page = await browser.new_page()
                    
                    # 设置视口和UA
                    await page.set_viewport_size({"width": 1920, "height": 1080})
                    await page.set_extra_http_headers({
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                    })
                    
                    logger.info("正在访问 skills.sh/trending...")
                    await page.goto("https://skills.sh/trending", timeout=60000)
                    
                    # 等待页面加载
                    await page.wait_for_load_state("networkidle")
                    await asyncio.sleep(2)  # 额外等待动态内容
                    
                    # 抓取基础列表
                    skills = await self._fetch_skill_list(page, top_n)
                    logger.info(f"成功抓取 {len(skills)} 个技能基础信息")
                    
                    # 如果启用，抓取详情页
                    if enable_detail and skills:
                        logger.info("开始抓取技能详情...")
                        skills = await self._fetch_skill_details(page, skills)
                    
                    await browser.close()
                    break
                    
            except Exception as e:
                logger.error(f"抓取失败 (尝试 {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # 指数退避
                    logger.info(f"等待 {wait_time} 秒后重试...")
                    await asyncio.sleep(wait_time)
                else:
                    logger.error("达到最大重试次数，抓取失败")
                    raise
        
        # 保存数据
        if skills:
            output_data = {
                "date": date_str,
                "fetch_time": datetime.now().isoformat(),
                "total": len(skills),
                "skills": skills
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
            logger.info(f"数据已保存: {output_file}")
        
        return skills
    
    async def _fetch_skill_list(self, page, top_n):
        """抓取技能列表"""
        skills = []
        
        try:
            # 尝试多种选择器
            selectors = [
                ".skill-item",
                "[data-testid='skill-item']",
                ".trending-item",
                ".skill-card"
            ]
            
            items = []
            for selector in selectors:
                try:
                    await page.wait_for_selector(selector, timeout=5000)
                    items = await page.query_selector_all(selector)
                    if items:
                        logger.info(f"使用选择器: {selector}, 找到 {len(items)} 个元素")
                        break
                except:
                    continue
            
            if not items:
                # 尝试从页面内容提取
                logger.warning("标准选择器未找到元素，尝试从页面内容提取...")
                items = await self._extract_from_page_content(page)
            
            for i, item in enumerate(items[:top_n]):
                try:
                    skill = await self._extract_skill_basic_info(item, i + 1)
                    if skill:
                        skills.append(skill)
                except Exception as e:
                    logger.warning(f"提取第 {i+1} 个技能信息失败: {e}")
                    continue
                    
        except Exception as e:
            logger.error(f"抓取技能列表失败: {e}")
        
        return skills
    
    async def _extract_from_page_content(self, page):
        """从页面内容提取技能信息"""
        return await page.evaluate('''() => {
            // 尝试多种可能的选择器
            const selectors = [
                '.skill-item',
                '[data-testid="skill-item"]',
                '.trending-item', 
                '.skill-card',
                '.skill',
                'article',
                '.card'
            ];
            
            for (const selector of selectors) {
                const elements = document.querySelectorAll(selector);
                if (elements.length > 0) {
                    return Array.from(elements).slice(0, 100);
                }
            }
            
            // 如果都找不到，返回所有包含skill类名的元素
            const allElements = document.querySelectorAll('*');
            const skillElements = [];
            allElements.forEach(el => {
                if (el.className && typeof el.className === 'string' && 
                    el.className.toLowerCase().includes('skill') &&
                    skillElements.length < 100) {
                    skillElements.push(el);
                }
            });
            
            return skillElements;
        }''')
    
    async def _extract_skill_basic_info(self, item, rank):
        """提取技能基础信息"""
        skill = {"rank": rank}
        
        # 尝试多种选择器获取名称
        name_selectors = [".skill-name", ".name", "h3", "h2", "h4", ".title", "a"]
        for selector in name_selectors:
            try:
                el = await item.query_selector(selector)
                if el:
                    text = await el.inner_text()
                    if text.strip():
                        skill["name"] = text.strip()
                        # 同时获取链接
                        href = await el.get_attribute("href")
                        if href:
                            skill["url"] = href if href.startswith("http") else f"https://skills.sh{href}"
                        break
            except:
                continue
        
        if "name" not in skill:
            skill["name"] = f"Unknown Skill #{rank}"
        
        # 获取描述
        desc_selectors = [".skill-description", ".description", ".desc", "p"]
        for selector in desc_selectors:
            try:
                el = await item.query_selector(selector)
                if el:
                    text = await el.inner_text()
                    if text.strip() and text.strip() != skill.get("name", ""):
                        skill["description"] = text.strip()
                        break
            except:
                continue
        
        if "description" not in skill:
            skill["description"] = "暂无描述"
        
        # 获取安装量
        install_selectors = [".install-count", ".installs", ".downloads", ".count"]
        for selector in install_selectors:
            try:
                el = await item.query_selector(selector)
                if el:
                    text = await el.inner_text()
                    if text.strip():
                        skill["installs"] = text.strip()
                        break
            except:
                continue
        
        if "installs" not in skill:
            skill["installs"] = "未知"
        
        # 获取作者
        author_selectors = [".author", ".creator", ".owner"]
        for selector in author_selectors:
            try:
                el = await item.query_selector(selector)
                if el:
                    text = await el.inner_text()
                    if text.strip():
                        skill["author"] = text.strip()
                        break
            except:
                continue
        
        # 获取标签
        try:
            tag_elements = await item.query_selector_all(".tag, .badge, .category")
            if tag_elements:
                tags = []
                for tag_el in tag_elements[:5]:  # 最多5个标签
                    tag_text = await tag_el.inner_text()
                    if tag_text.strip():
                        tags.append(tag_text.strip())
                if tags:
                    skill["tags"] = tags
        except:
            pass
        
        return skill
    
    async def _fetch_skill_details(self, page, skills):
        """抓取技能详情页信息"""
        delay = self.config.get("fetch", {}).get("delay_between_requests", 1.0)
        
        for i, skill in enumerate(skills):
            if "url" not in skill:
                continue
                
            try:
                logger.info(f"[{i+1}/{len(skills)}] 抓取详情: {skill['name']}")
                
                await page.goto(skill["url"], timeout=30000)
                await page.wait_for_load_state("networkidle")
                await asyncio.sleep(delay)
                
                # 获取更详细的描述
                detail_selectors = [
                    ".skill-detail-description",
                    ".readme",
                    ".description-full",
                    "article"
                ]
                
                for selector in detail_selectors:
                    try:
                        el = await page.query_selector(selector)
                        if el:
                            text = await el.inner_text()
                            if len(text.strip()) > len(skill.get("description", "")):
                                skill["description"] = text.strip()[:500]  # 限制长度
                                break
                    except:
                        continue
                
                # 获取使用示例
                try:
                    example_el = await page.query_selector(".example, .usage, pre code")
                    if example_el:
                        skill["example"] = await example_el.inner_text()
                except:
                    pass
                
            except Exception as e:
                logger.warning(f"抓取 {skill['name']} 详情失败: {e}")
                continue
        
        return skills


def fetch_trending_skills(date_str=None, config_path=None):
    """
    同步接口：抓取技能排行榜
    
    Args:
        date_str: 日期字符串 (YYYY-MM-DD)
        config_path: 配置文件路径
        
    Returns:
        list: 技能数据列表
    """
    fetcher = SkillsFetcher(config_path)
    return asyncio.run(fetcher.fetch_trending_skills(date_str))


if __name__ == "__main__":
    import sys
    
    # 支持命令行参数指定日期
    date_str = sys.argv[1] if len(sys.argv) > 1 else None
    
    try:
        skills = fetch_trending_skills(date_str)
        print(f"\n成功抓取 {len(skills)} 个技能")
        
        # 显示前5个
        for skill in skills[:5]:
            print(f"\n#{skill['rank']} {skill['name']}")
            print(f"  描述: {skill['description'][:100]}...")
            print(f"  安装量: {skill.get('installs', 'N/A')}")
            
    except Exception as e:
        logger.error(f"执行失败: {e}")
        sys.exit(1)
