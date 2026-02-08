import asyncio
from playwright.async_api import async_playwright
import json
import os

async def fetch_trending():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        print("Navigating to skills.sh/trending...")
        await page.goto("https://skills.sh/trending", timeout=60000)
        
        # 等待列表加载
        await page.wait_for_selector(".skill-item", timeout=10000)
        
        skills = []
        items = await page.query_selector_all(".skill-item")
        
        for i, item in enumerate(items[:20]):  # 先抓取前20个作为核心分析
            name = await (await item.query_selector(".skill-name")).inner_text()
            desc = await (await item.query_selector(".skill-description")).inner_text()
            installs = await (await item.query_selector(".install-count")).inner_text()
            url = await (await item.query_selector("a")).get_attribute("href")
            
            skills.append({
                "rank": i + 1,
                "name": name.strip(),
                "description": desc.strip(),
                "installs": installs.strip(),
                "url": f"https://skills.sh{url}" if url.startswith("/") else url
            })
            
        await browser.close()
        
        output_path = r"C:\Users\泥巴猪\.openclaw\skills\skills-trending-daily\data.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(skills, f, ensure_ascii=False, indent=2)
        print(f"Successfully fetched {len(skills)} skills.")

if __name__ == "__main__":
    asyncio.run(fetch_trending())
