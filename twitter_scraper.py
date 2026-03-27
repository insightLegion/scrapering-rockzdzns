import asyncio
import pandas as pd
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async
import re
import os
from dotenv import load_dotenv

load_dotenv()

# Configuration
SEARCH_QUERIES = [
    "esports team",
    "crypto launch",
    "casino platform",
    "betting platform",
    "web3 project",
    "gaming organization"
]

MIN_FOLLOWERS = 1000
MAX_FOLLOWERS = 25000
OUTPUT_FILE = "leads_twitter.csv"

async def extract_follower_count(text):
    """Converts Twitter's follower text (e.g., '1.5K', '20.1M') to an integer."""
    if not text:
        return 0
    text = text.replace(',', '').upper().strip()
    match = re.search(r'([\d.]+)([KMB]?)', text)
    if not match:
        return 0
    
    number = float(match.group(1))
    suffix = match.group(2)
    
    if suffix == 'K':
        return int(number * 1000)
    elif suffix == 'M':
        return int(number * 1000000)
    elif suffix == 'B':
        return int(number * 1000000000)
    return int(number)

async def scrape_twitter_leads(queries):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        await stealth_async(page)
        
        leads = []
        
        print("Starting High-Volume Twitter Lead Generation...")
        await page.goto("https://x.com/search?q=esports%20team&src=typed_query&f=user")
        
        try:
            await page.wait_for_selector('input[data-testid="SearchBox_Search_Input"]', timeout=30000)
        except:
            print("Please log in manually if needed.")
            await page.wait_for_selector('input[data-testid="SearchBox_Search_Input"]', timeout=300000)

        for query in queries:
            print(f"Searching for: {query}")
            search_url = f"https://x.com/search?q={query.replace(' ', '%20')}&src=typed_query&f=user"
            await page.goto(search_url)
            await page.wait_for_timeout(3000)
            
            # Scroll aggressively to load many accounts
            total_scrolls = 15
            for i in range(total_scrolls):
                await page.mouse.wheel(0, 3000)
                await page.wait_for_timeout(1500)
                print(f"Scrolling ({i+1}/{total_scrolls})...")
            
            # Extract user cells
            user_cells = await page.query_selector_all('div[data-testid="UserCell"]')
            print(f"Found {len(user_cells)} potential leads for '{query}'")
            
            for cell in user_cells:
                try:
                    name_elem = await cell.query_selector('div[dir="ltr"] > span')
                    username_elem = await cell.query_selector('span:has-text("@")')
                    bio_elem = await cell.query_selector('div[dir="auto"]')
                    
                    username = await username_elem.inner_text() if username_elem else None
                    if not username: continue
                    
                    leads.append({
                        "Platform": "Twitter/X",
                        "Username": username.replace('@', ''),
                        "Name": await name_elem.inner_text() if name_elem else "",
                        "Bio": await bio_elem.inner_text() if bio_elem else "",
                        "Link": f"https://x.com/{username.replace('@', '')}",
                        "Niche": query
                    })
                except Exception as e:
                    continue
        
        # Save to CSV
        df = pd.DataFrame(leads)
        df.drop_duplicates(subset=["Username"], inplace=True)
        df.to_csv(OUTPUT_FILE, index=False)
        print(f"High-volume scraping complete. {len(df)} leads saved to {OUTPUT_FILE}")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_twitter_leads(SEARCH_QUERIES))
