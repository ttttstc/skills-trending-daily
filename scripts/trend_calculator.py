import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TrendCalculator:
    """技能趋势计算器"""
    
    def __init__(self, data_dir=None):
        if data_dir is None:
            self.data_dir = Path(__file__).parent.parent / "data" / "history"
        else:
            self.data_dir = Path(data_dir)
        
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def get_available_dates(self):
        """获取所有可用的历史数据日期"""
        dates = []
        for file in self.data_dir.glob("*.json"):
            try:
                date_str = file.stem
                datetime.strptime(date_str, "%Y-%m-%d")
                dates.append(date_str)
            except ValueError:
                continue
        
        return sorted(dates, reverse=True)
    
    def load_data_by_date(self, date_str):
        """加载指定日期的数据"""
        file_path = self.data_dir / f"{date_str}.json"
        
        if not file_path.exists():
            logger.warning(f"未找到 {date_str} 的数据")
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载 {date_str} 数据失败: {e}")
            return None
    
    def parse_installs(self, installs_str):
        """
        解析安装量字符串为数字
        
        Args:
            installs_str: 如 "15.2k", "1.5M", "1234"
            
        Returns:
            int: 安装量数字
        """
        if not installs_str or installs_str == "未知":
            return 0
        
        try:
            # 去除空格和逗号
            s = installs_str.strip().replace(",", "").replace(" ", "").lower()
            
            # 处理 k/m/b 后缀
            multiplier = 1
            if s.endswith('k'):
                multiplier = 1000
                s = s[:-1]
            elif s.endswith('m'):
                multiplier = 1000000
                s = s[:-1]
            elif s.endswith('b'):
                multiplier = 1000000000
                s = s[:-1]
            
            return int(float(s) * multiplier)
        except:
            return 0
    
    def calculate_trends(self, current_date=None, compare_with="previous"):
        """
        计算技能趋势
        
        Args:
            current_date: 当前日期 (YYYY-MM-DD)，默认为今天
            compare_with: 对比基准 ("previous"/"yesterday"/"last_week")
            
        Returns:
            dict: 包含趋势分析的数据
        """
        if current_date is None:
            current_date = datetime.now().strftime("%Y-%m-%d")
        
        # 加载当前数据
        current_data = self.load_data_by_date(current_date)
        if not current_data:
            logger.error(f"无法加载 {current_date} 的数据")
            return None
        
        current_skills = current_data.get("skills", [])
        
        # 确定对比日期
        compare_date = self._get_compare_date(current_date, compare_with)
        if not compare_date:
            logger.warning("无法确定对比日期，将只返回当前数据")
            return self._enrich_current_data(current_skills)
        
        # 加载历史数据
        historical_data = self.load_data_by_date(compare_date)
        if not historical_data:
            logger.warning(f"无法加载 {compare_date} 的历史数据")
            return self._enrich_current_data(current_skills)
        
        historical_skills = {s["name"]: s for s in historical_data.get("skills", [])}
        
        # 计算趋势
        enriched_skills = []
        new_skills = []
        rising_skills = []
        falling_skills = []
        hot_skills = []
        
        for skill in current_skills:
            name = skill.get("name", "")
            current_rank = skill.get("rank", 0)
            
            enriched_skill = skill.copy()
            enriched_skill["previous_rank"] = None
            enriched_skill["rank_change"] = 0
            enriched_skill["install_growth"] = 0
            enriched_skill["trend_status"] = "→ Stable"
            enriched_skill["is_new"] = False
            enriched_skill["is_hot"] = False
            
            if name in historical_skills:
                hist_skill = historical_skills[name]
                previous_rank = hist_skill.get("rank", 0)
                
                enriched_skill["previous_rank"] = previous_rank
                enriched_skill["rank_change"] = previous_rank - current_rank  # 正数表示上升
                
                # 计算安装量增长
                current_installs = self.parse_installs(skill.get("installs", "0"))
                previous_installs = self.parse_installs(hist_skill.get("installs", "0"))
                
                if previous_installs > 0:
                    growth = ((current_installs - previous_installs) / previous_installs) * 100
                    enriched_skill["install_growth"] = round(growth, 2)
                
                # 判断趋势状态
                if enriched_skill["rank_change"] >= 5:
                    enriched_skill["trend_status"] = "↑ Rising"
                    rising_skills.append(enriched_skill)
                elif enriched_skill["rank_change"] <= -5:
                    enriched_skill["trend_status"] = "↓ Falling"
                    falling_skills.append(enriched_skill)
                
                # 判断热门
                if enriched_skill["install_growth"] > 20:
                    enriched_skill["is_hot"] = True
                    hot_skills.append(enriched_skill)
                    
            else:
                # 新技能
                enriched_skill["is_new"] = True
                enriched_skill["trend_status"] = "🔥 New"
                new_skills.append(enriched_skill)
            
            enriched_skills.append(enriched_skill)
        
        # 生成统计信息
        stats = {
            "total": len(enriched_skills),
            "new_count": len(new_skills),
            "rising_count": len(rising_skills),
            "falling_count": len(falling_skills),
            "hot_count": len(hot_skills),
            "compare_date": compare_date,
            "current_date": current_date
        }
        
        result = {
            "date": current_date,
            "compare_with": compare_date,
            "stats": stats,
            "skills": enriched_skills,
            "new_skills": new_skills,
            "rising_skills": sorted(rising_skills, key=lambda x: x["rank_change"], reverse=True),
            "hot_skills": sorted(hot_skills, key=lambda x: x["install_growth"], reverse=True)
        }
        
        logger.info(f"趋势计算完成: {stats['total']} 个技能, "
                   f"{stats['new_count']} 个新星, "
                   f"{stats['rising_count']} 个上升, "
                   f"{stats['hot_count']} 个热门")
        
        return result
    
    def _get_compare_date(self, current_date, compare_with):
        """获取对比日期"""
        available_dates = self.get_available_dates()
        
        if current_date not in available_dates:
            available_dates.append(current_date)
            available_dates.sort(reverse=True)
        
        current_idx = available_dates.index(current_date)
        
        if compare_with == "previous":
            # 上一个有数据的日期
            if current_idx < len(available_dates) - 1:
                return available_dates[current_idx + 1]
        
        elif compare_with == "yesterday":
            # 昨天
            yesterday = (datetime.strptime(current_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
            if yesterday in available_dates:
                return yesterday
            # 如果没有昨天数据，找最近的历史数据
            if current_idx < len(available_dates) - 1:
                return available_dates[current_idx + 1]
        
        elif compare_with == "last_week":
            # 上周同一天
            last_week = (datetime.strptime(current_date, "%Y-%m-%d") - timedelta(days=7)).strftime("%Y-%m-%d")
            if last_week in available_dates:
                return last_week
        
        return None
    
    def _enrich_current_data(self, skills):
        """仅丰富当前数据（无历史对比）"""
        enriched = []
        for skill in skills:
            enriched_skill = skill.copy()
            enriched_skill["previous_rank"] = None
            enriched_skill["rank_change"] = 0
            enriched_skill["install_growth"] = 0
            enriched_skill["trend_status"] = "→ Stable"
            enriched_skill["is_new"] = False
            enriched_skill["is_hot"] = False
            enriched.append(enriched_skill)
        
        return {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "compare_with": None,
            "stats": {
                "total": len(enriched),
                "new_count": 0,
                "rising_count": 0,
                "falling_count": 0,
                "hot_count": 0
            },
            "skills": enriched,
            "new_skills": [],
            "rising_skills": [],
            "hot_skills": []
        }
    
    def save_trend_data(self, trend_data, date_str=None):
        """保存趋势数据"""
        if date_str is None:
            date_str = trend_data.get("date", datetime.now().strftime("%Y-%m-%d"))
        
        output_file = self.data_dir / f"{date_str}_trend.json"
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(trend_data, f, ensure_ascii=False, indent=2)
            logger.info(f"趋势数据已保存: {output_file}")
            return True
        except Exception as e:
            logger.error(f"保存趋势数据失败: {e}")
            return False
    
    def generate_trend_report(self, days=7):
        """
        生成多天的趋势报告
        
        Args:
            days: 统计天数
            
        Returns:
            dict: 趋势报告
        """
        dates = self.get_available_dates()[:days]
        
        if len(dates) < 2:
            logger.warning("历史数据不足，无法生成趋势报告")
            return None
        
        report = {
            "period": f"{dates[-1]} to {dates[0]}",
            "days": len(dates),
            "daily_stats": [],
            "top_rising": [],
            "top_falling": [],
            "consistently_hot": []
        }
        
        all_skills_history = {}
        
        for date in dates:
            data = self.load_data_by_date(date)
            if data:
                for skill in data.get("skills", []):
                    name = skill.get("name", "")
                    if name not in all_skills_history:
                        all_skills_history[name] = []
                    all_skills_history[name].append({
                        "date": date,
                        "rank": skill.get("rank", 0),
                        "installs": skill.get("installs", "0")
                    })
        
        # 计算持续上升/下降的技能
        for name, history in all_skills_history.items():
            if len(history) >= 3:
                ranks = [h["rank"] for h in history]
                
                # 检查是否持续上升
                if all(ranks[i] > ranks[i+1] for i in range(len(ranks)-1)):
                    report["top_rising"].append({
                        "name": name,
                        "history": history
                    })
                
                # 检查是否持续下降
                elif all(ranks[i] < ranks[i+1] for i in range(len(ranks)-1)):
                    report["top_falling"].append({
                        "name": name,
                        "history": history
                    })
        
        logger.info(f"趋势报告生成完成: 分析了 {len(dates)} 天的数据")
        return report


def calculate_trends(date_str=None, compare_with="previous", data_dir=None):
    """
    计算趋势的便捷函数
    
    Args:
        date_str: 日期字符串
        compare_with: 对比基准
        data_dir: 数据目录
        
    Returns:
        dict: 趋势数据
    """
    calculator = TrendCalculator(data_dir)
    return calculator.calculate_trends(date_str, compare_with)


if __name__ == "__main__":
    import sys
    
    date_str = sys.argv[1] if len(sys.argv) > 1 else None
    
    calculator = TrendCalculator()
    
    # 显示可用日期
    available = calculator.get_available_dates()
    print(f"可用数据日期: {available[:10]}")  # 显示前10个
    
    # 计算趋势
    trends = calculator.calculate_trends(date_str)
    
    if trends:
        print(f"\n趋势统计:")
        print(f"  总技能数: {trends['stats']['total']}")
        print(f"  新星技能: {trends['stats']['new_count']}")
        print(f"  上升技能: {trends['stats']['rising_count']}")
        print(f"  下降技能: {trends['stats']['falling_count']}")
        print(f"  热门技能: {trends['stats']['hot_count']}")
        
        if trends.get("rising_skills"):
            print(f"\n上升最快:")
            for skill in trends["rising_skills"][:3]:
                print(f"  {skill['name']}: ↑{skill['rank_change']} 位")
        
        if trends.get("hot_skills"):
            print(f"\n最热门:")
            for skill in trends["hot_skills"][:3]:
                print(f"  {skill['name']}: +{skill['install_growth']}%")
