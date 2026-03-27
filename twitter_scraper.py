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
        browser = await p.chromium.launch(headless=False) # Headless=False to allow manual login if needed
        context = await browser.new_context()
        page = await context.new_page()
        await stealth_async(page)
        
        leads = []
        
        print("Starting Twitter Lead Generation...")
        print("Please log in to your Twitter account if prompted.")
        
        await page.goto("https://x.com/search?q=esports%20team&src=typed_query&f=user")
        
        # Give user time to login if necessary
        # We can detect if login is needed by checking for the login button or specific URL
        # For simplicity, we'll wait for a bit or until the search input is visible
        try:
            await page.wait_for_selector('input[data-testid="SearchBox_Search_Input"]', timeout=30000)
        except:
            print("Login might be required. Please log in manually in the browser window.")
            # Wait for user to login and navigate back to search or just wait for search box
            await page.wait_for_selector('input[data-testid="SearchBox_Search_Input"]', timeout=300000)

        for query in queries:
            print(f"Searching for: {query}")
            search_url = f"https://x.com/search?q={query.replace(' ', '%20')}&src=typed_query&f=user"
            await page.goto(search_url)
            await page.wait_for_timeout(3000) # Wait for results to load
            
            # Scroll to load more users
            for _ in range(3):
                await page.mouse.wheel(0, 2000)
                await page.wait_for_timeout(2000)
            
            # Extract user cards
            user_cells = await page.query_selector_all('div[data-testid="UserCell"]')
            
            for cell in user_cells:
                try:
                    name_elem = await cell.query_selector('div[dir="ltr"] > span')
                    username_elem = await cell.query_selector('span:has-text("@")')
                    bio_elem = await cell.query_selector('div[dir="auto"]')
                    
                    # Followers are tricky in search results, often not directly visible without hovering or clicking
                    # However, we can click into the profile or use a more advanced search
                    # For now, let's grab username and bio, then visit profile for followers
                    
                    username = await username_elem.inner_text() if username_elem else None
                    if not username: continue
                    
                    # Visit profile to get follower count and bio details
                    profile_url = f"https://x.com/{username.replace('@', '')}"
                    
                    # We'll use a new tab to avoid losing search results? Or just go and come back
                    # Let's use a new page for profile extraction to be safer
                    profile_page = await context.new_page()
                    await stealth_async(profile_page)
                    await profile_page.goto(profile_url)
                    await profile_page.wait_for_timeout(2000)
                    
                    # Extract followers
                    follower_elem = await profile_page.query_selector('a[href$="/verified_followers"] span, a[href$="/followers"] span')
                    if not follower_elem:
                        # Try alternative selector
                        follower_elem = await profile_page.query_selector('text=/Follower/')
                    
                    follower_text = await follower_elem.inner_text() if follower_elem else "0"
                    follower_count = await extract_follower_count(follower_text)
                    
                    if MIN_FOLLOWERS <= follower_count <= MAX_FOLLOWERS:
                        bio = await profile_page.query_selector('div[data-testid="UserDescription"]')
                        bio_text = await bio.inner_text() if bio else ""
                        
                        link_elem = await profile_page.query_selector('a[data-testid="UserProfileHeader_Items"] span')
                        link = await link_elem.inner_text() if link_elem else ""

                        leads.append({
                            "Name": await name_elem.inner_text() if name_elem else "",
                            "Username": username,
                            "Followers": follower_count,
                            "Bio": bio_text,
                            "Link": link,
                            "Niche": query
                        })
                        print(f"Found Lead: {username} ({follower_count} followers)")
                    
                    await profile_page.close()
                    
                except Exception as e:
                    print(f"Error extracting lead: {e}")
                    continue
        
        # Save to CSV
        df = pd.DataFrame(leads)
        df.drop_duplicates(subset=["Username"], inplace=True)
        df.to_csv(OUTPUT_FILE, index=False)
        print(f"Scraping complete. {len(df)} leads saved to {OUTPUT_FILE}")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_twitter_leads(SEARCH_QUERIES))
