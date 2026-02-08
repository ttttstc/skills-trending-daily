import json
import os
from datetime import datetime
from pathlib import Path
import logging
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SkillsAnalyzer:
    """技能 AI 分析器"""
    
    # 预定义的技能分类
    CATEGORIES = [
        "Development Tools",
        "AI/ML", 
        "DevOps",
        "Frontend",
        "Backend",
        "Documentation",
        "Utilities",
        "Testing",
        "Security",
        "Database",
        "Mobile",
        "Other"
    ]
    
    def __init__(self, config_path=None):
        self.config = self._load_config(config_path)
        self.cache_dir = Path(__file__).parent.parent / "data" / "cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.llm_client = None
        
    def _load_config(self, config_path):
        """加载配置文件"""
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config.json"
        
        default_config = {
            "llm": {
                "provider": "gemini",
                "api_key": os.getenv("GEMINI_API_KEY", ""),
                "base_url": "https://generativelanguage.googleapis.com/v1beta",
                "model": "gemini-1.5-flash",
                "temperature": 0.7,
                "max_tokens": 800
            }
        }
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    default_config["llm"].update(config.get("llm", {}))
                    return default_config
            except Exception as e:
                logger.error(f"加载配置失败: {e}")
        
        return default_config
    
    def _get_llm_client(self):
        """获取 LLM 客户端"""
        if self.llm_client is None:
            llm_config = self.config.get("llm", {})
            provider = llm_config.get("provider", "gemini").lower()
            
            try:
                if provider == "gemini":
                    self.llm_client = self._init_gemini_client(llm_config)
                else:
                    # 兼容 OpenAI 格式
                    self.llm_client = self._init_openai_client(llm_config)
                logger.info(f"✓ LLM 客户端初始化成功 ({provider})")
            except ImportError as e:
                logger.error(f"未安装必要的库: {e}")
                raise
            except Exception as e:
                logger.error(f"初始化 LLM 客户端失败: {e}")
                raise
        
        return self.llm_client
    
    def _init_gemini_client(self, llm_config):
        """初始化 Gemini 客户端"""
        try:
            import google.generativeai as genai
        except ImportError:
            logger.error("""
⚠️  未安装 Google Generative AI 库！

请运行以下命令安装：
    pip install google-generativeai

或者禁用 AI 深度分析功能（使用基础分析）。
""")
            raise
        
        api_key = llm_config.get("api_key")
        if not api_key:
            raise ValueError("未配置 Gemini API Key")
        
        genai.configure(api_key=api_key)
        return genai
    
    def _init_openai_client(self, llm_config):
        """初始化 OpenAI 客户端"""
        try:
            import openai
        except ImportError:
            logger.error("""
⚠️  未安装 OpenAI 库！

请运行以下命令安装：
    pip install openai

或者改用 Gemini（推荐）并安装：
    pip install google-generativeai
""")
            raise
        
        return openai.OpenAI(
            api_key=llm_config.get("api_key"),
            base_url=llm_config.get("base_url", "https://api.openai.com/v1")
        )
    
    def _get_cache_key(self, skill_name, skill_desc):
        """生成缓存键"""
        import hashlib
        content = f"{skill_name}:{skill_desc[:100]}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def _get_cached_result(self, cache_key):
        """从缓存获取结果"""
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        if cache_file.exists():
            try:
                # 检查缓存是否过期（7天）
                mtime = cache_file.stat().st_mtime
                if time.time() - mtime < 7 * 24 * 3600:
                    with open(cache_file, 'r', encoding='utf-8') as f:
                        return json.load(f)
            except Exception as e:
                logger.warning(f"读取缓存失败: {e}")
        
        return None
    
    def _save_cache(self, cache_key, result):
        """保存结果到缓存"""
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"保存缓存失败: {e}")
    
    def _build_analysis_prompt(self, skill):
        """构建分析提示词"""
        name = skill.get("name", "")
        description = skill.get("description", "")
        installs = skill.get("installs", "未知")
        tags = skill.get("tags", [])
        
        tags_str = ", ".join(tags) if tags else "无"
        
        prompt = f"""请分析以下开发者工具/技能，并提供结构化信息：

技能名称: {name}
描述: {description}
安装量: {installs}
标签: {tags_str}

请提供以下信息（以JSON格式返回）:
{{
    "category": "分类（从以下选择一个: Development Tools, AI/ML, DevOps, Frontend, Backend, Documentation, Utilities, Testing, Security, Database, Mobile, Other）",
    "ai_summary": "中文价值总结，2-3句话，说明这个技能解决什么问题，有什么价值",
    "key_features": ["关键特性1", "关键特性2", "关键特性3"],
    "target_audience": "目标用户群体，如: 前端开发者、DevOps工程师、全栈开发者等",
    "use_cases": ["典型使用场景1", "典型使用场景2"],
    "difficulty": "学习难度（入门/中级/高级）",
    "value_score": "价值评分（1-10）"
}}

请确保返回的是合法的JSON格式，不要包含任何其他文本。"""
        
        return prompt
    
    def analyze_skill(self, skill, use_cache=True):
        """
        分析单个技能
        
        Args:
            skill: 技能数据字典
            use_cache: 是否使用缓存
            
        Returns:
            dict: 分析结果
        """
        name = skill.get("name", "")
        description = skill.get("description", "")
        cache_key = self._get_cache_key(name, description)
        
        if use_cache:
            cached = self._get_cached_result(cache_key)
            if cached:
                logger.debug(f"使用缓存结果: {name}")
                return cached
        
        # 检查是否有 LLM 配置
        llm_config = self.config.get("llm", {})
        if not llm_config.get("api_key"):
            logger.warning("""
⚠️  未配置 Gemini API Key，使用基础分析模式

如需启用 AI 深度分析功能，请：
1. 访问 https://ai.google.dev/ 获取 API Key
2. 在 config.json 中配置：
   {
     "llm": {
       "provider": "gemini",
       "api_key": "your-gemini-api-key",
       "model": "gemini-1.5-flash"
     }
   }
3. 安装依赖：pip install google-generativeai
""")
            return self._get_default_analysis(skill)
        
        try:
            client = self._get_llm_client()
            llm_config = self.config.get("llm", {})
            provider = llm_config.get("provider", "gemini").lower()
            
            prompt = self._build_analysis_prompt(skill)
            
            logger.info(f"🤖 正在深度分析技能: {name} ({provider})")
            
            # 根据 provider 调用不同的 API
            if provider == "gemini":
                content = self._call_gemini_api(client, llm_config, prompt)
            else:
                content = self._call_openai_api(client, llm_config, prompt)
            
            # 解析 JSON 响应
            result = self._parse_llm_response(content)
            
            # 验证必要字段
            required_fields = ["category", "ai_summary", "key_features", "target_audience", "use_cases"]
            for field in required_fields:
                if field not in result:
                    result[field] = self._get_default_value(field)
            
            # 确保分类在预定义列表中
            if result["category"] not in self.CATEGORIES:
                result["category"] = "Other"
            
            # 保存缓存
            if use_cache:
                self._save_cache(cache_key, result)
            
            logger.info(f"✓ 完成分析: {name} ({result.get('category', 'N/A')})")
            return result
            
        except Exception as e:
            logger.error(f"❌ 分析技能 {name} 失败: {e}")
            return self._get_default_analysis(skill)
    
    def _call_gemini_api(self, client, llm_config, prompt):
        """调用 Gemini API"""
        model_name = llm_config.get("model", "gemini-1.5-flash")
        
        model = client.GenerativeModel(model_name)
        response = model.generate_content(
            prompt,
            generation_config=client.types.GenerationConfig(
                temperature=llm_config.get("temperature", 0.7),
                max_output_tokens=llm_config.get("max_tokens", 800)
            )
        )
        
        return response.text
    
    def _call_openai_api(self, client, llm_config, prompt):
        """调用 OpenAI API"""
        response = client.chat.completions.create(
            model=llm_config.get("model", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": "你是一个专业的开发者工具分析师，擅长评估技术技能的价值和适用场景。请提供简洁、准确的分析。"},
                {"role": "user", "content": prompt}
            ],
            temperature=llm_config.get("temperature", 0.7),
            max_tokens=llm_config.get("max_tokens", 800)
        )
        
        return response.choices[0].message.content
    
    def _parse_llm_response(self, content):
        """解析 LLM 响应"""
        try:
            # 尝试直接解析
            return json.loads(content)
        except json.JSONDecodeError:
            # 尝试从文本中提取 JSON
            import re
            json_match = re.search(r'\{[\s\S]*\}', content if content else "")
            if json_match:
                return json.loads(json_match.group())
            else:
                raise ValueError("无法解析 LLM 响应")
    
    def analyze_skills(self, skills, batch_size=5, delay=1.0):
        """
        批量分析技能
        
        Args:
            skills: 技能列表
            batch_size: 每批处理的技能数
            delay: 批次间延迟（秒）
            
        Returns:
            list: 带分析结果的技能列表
        """
        analyzed_skills = []
        total = len(skills)
        
        for i, skill in enumerate(skills):
            try:
                logger.info(f"[{i+1}/{total}] 分析中: {skill.get('name', 'Unknown')}")
                
                analysis = self.analyze_skill(skill, use_cache=True)
                
                # 合并分析结果到技能数据
                skill_with_analysis = skill.copy()
                skill_with_analysis.update(analysis)
                analyzed_skills.append(skill_with_analysis)
                
                # 批次延迟
                if (i + 1) % batch_size == 0 and i < total - 1:
                    logger.info(f"批次处理完成，等待 {delay} 秒...")
                    time.sleep(delay)
                    
            except Exception as e:
                logger.error(f"分析失败: {e}")
                # 使用默认分析
                skill_with_analysis = skill.copy()
                skill_with_analysis.update(self._get_default_analysis(skill))
                analyzed_skills.append(skill_with_analysis)
        
        logger.info(f"完成分析 {len(analyzed_skills)}/{total} 个技能")
        return analyzed_skills
    
    def _get_default_analysis(self, skill):
        """获取默认分析结果"""
        name = skill.get("name", "")
        description = skill.get("description", "")
        
        return {
            "category": self._guess_category(name, description),
            "ai_summary": f"{name} 是一个开发者工具，{description[:50]}...",
            "key_features": ["自动化工作流程", "提升开发效率", "简化复杂任务"],
            "target_audience": "开发者",
            "use_cases": ["日常开发工作", "项目管理"],
            "difficulty": "中级",
            "value_score": "7"
        }
    
    def _guess_category(self, name, description):
        """根据名称和描述猜测分类"""
        text = (name + " " + description).lower()
        
        category_keywords = {
            "AI/ML": ["ai", "ml", "machine learning", "gpt", "llm", "model", "neural"],
            "DevOps": ["deploy", "ci/cd", "docker", "kubernetes", "k8s", "pipeline", "infra"],
            "Frontend": ["react", "vue", "angular", "css", "html", "ui", "frontend", "web"],
            "Backend": ["api", "server", "backend", "database", "sql", "rest", "graphql"],
            "Documentation": ["doc", "readme", "markdown", "note", "diagram"],
            "Testing": ["test", "jest", "pytest", "cypress", "selenium"],
            "Security": ["security", "auth", "oauth", "jwt", "encrypt", "vulnerability"],
            "Database": ["database", "sql", "mongodb", "redis", "postgres", "mysql"],
            "Mobile": ["mobile", "ios", "android", "react native", "flutter"],
        }
        
        for category, keywords in category_keywords.items():
            if any(kw in text for kw in keywords):
                return category
        
        return "Development Tools"
    
    def _get_default_value(self, field):
        """获取默认字段值"""
        defaults = {
            "category": "Other",
            "ai_summary": "暂无详细分析",
            "key_features": [],
            "target_audience": "开发者",
            "use_cases": [],
            "difficulty": "中级",
            "value_score": "5"
        }
        return defaults.get(field, "")
    
    def save_analysis(self, analyzed_skills, date_str=None):
        """保存分析结果"""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        data_dir = Path(__file__).parent.parent / "data" / "history"
        data_dir.mkdir(parents=True, exist_ok=True)
        
        output_file = data_dir / f"{date_str}_analyzed.json"
        
        try:
            output_data = {
                "date": date_str,
                "analysis_time": datetime.now().isoformat(),
                "total": len(analyzed_skills),
                "skills": analyzed_skills
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"分析结果已保存: {output_file}")
            return True
        except Exception as e:
            logger.error(f"保存分析结果失败: {e}")
            return False


def analyze_skills(skills, config_path=None):
    """
    分析技能的便捷函数
    
    Args:
        skills: 技能列表
        config_path: 配置文件路径
        
    Returns:
        list: 带分析结果的技能列表
    """
    analyzer = SkillsAnalyzer(config_path)
    return analyzer.analyze_skills(skills)


if __name__ == "__main__":
    import sys
    
    # 测试分析功能
    test_skills = [
        {
            "name": "React Developer Tools",
            "description": "Browser extension for debugging React applications",
            "installs": "3.2M",
            "rank": 1
        },
        {
            "name": "Docker",
            "description": "Containerization platform for building and deploying applications",
            "installs": "2.8M",
            "rank": 2
        }
    ]
    
    print("测试技能分析...")
    analyzer = SkillsAnalyzer()
    
    # 检查配置
    config = analyzer.config.get("llm", {})
    if not config.get("api_key"):
        print("\n⚠️  未配置 Gemini API Key")
        print("\n如需启用 AI 深度分析功能，请：")
        print("1. 访问 https://ai.google.dev/ 获取 API Key")
        print("2. 在 config.json 中配置 llm.api_key")
        print("3. 安装依赖: pip install google-generativeai")
        print("\n当前使用基础分析模式（无需 API Key）...")
    
    results = analyzer.analyze_skills(test_skills)
    
    for skill in results:
        print(f"\n{skill['name']}:")
        print(f"  分类: {skill.get('category', 'N/A')}")
        print(f"  总结: {skill.get('ai_summary', 'N/A')[:80]}...")
        print(f"  目标用户: {skill.get('target_audience', 'N/A')}")
