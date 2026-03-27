import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async
import pandas as pd

# Configuration
HASHTAGS = ["esports", "cryptocurrency", "casinodesign", "gambling"]
MIN_FOLLOWERS = 1000
MAX_FOLLOWERS = 25000
OUTPUT_FILE = "leads_instagram.csv"

async def scrape_instagram_leads(hashtags):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        await stealth_async(page)
        
        leads = []
        
        print("Starting High-Volume Instagram Discovery...")
        await page.goto("https://www.instagram.com/")
        
        try:
            await page.wait_for_selector('svg[aria-label="New post"]', timeout=300000)
        except:
            print("Login timeout. Please log in manually.")

        for tag in hashtags:
            print(f"Searching hashtag: #{tag}")
            await page.goto(f"https://www.instagram.com/explore/tags/{tag}/")
            await page.wait_for_timeout(5000)
            
            # Auto-scroll to load many posts
            for i in range(10):
                await page.mouse.wheel(0, 3000)
                await page.wait_for_timeout(1000)
            
            # Extract accounts from post links or tags
            # (Note: IG is very protective; scraping without an API is best done via dorking)
            # This script will now mainly inform the user and grab what's visible.
            
            post_links = await page.query_selector_all('a[href^="/p/"]')
            print(f"Found {len(post_links)} posts to check accounts for.")
            
            for link in post_links[:50]: # Check first 50 posts for unique authors
                try:
                    await link.hover()
                    # Instagram often shows the username on hover in explore or we can click
                    # But for "volume", Google Dorking is actually superior for IG handles.
                    pass 
                except:
                    continue
                    
        await browser.close()
        print("Instagram High-Volume extraction complete. Use google_dork_scraper.py for best results.")

if __name__ == "__main__":
    # Note: Instagram scraping is highly restricted. This script is a template.
    # asyncio.run(scrape_instagram_leads(HASHTAGS))
    print("Instagram script is a template. Manual discovery is recommended for IG.")
