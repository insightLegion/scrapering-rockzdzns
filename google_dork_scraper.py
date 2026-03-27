from playwright.sync_api import sync_playwright
import pandas as pd
import time
import urllib.parse

# Configuration
DORK_QUERIES = [
    'site:twitter.com "crypto launch" -inurl:status',
    'site:x.com "casino platform" -inurl:status',
    'site:instagram.com "esports team" "followers"',
    'site:instagram.com "web3 project" "linkinbio"',
    'site:twitter.com "gambling app" "partnership"',
    'site:twitter.com "corporate design agency" "dm for inquiries"'
]

OUTPUT_FILE = "leads_google_dork.csv"

def google_dork_scrape():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        all_leads = []
        
        for query in DORK_QUERIES:
            print(f"Dorking: {query}")
            search_url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            page.goto(search_url)
            time.sleep(3) # Initial wait
            
            # Scrape multiple pages
            for page_num in range(3):
                # Extract results
                results = page.query_selector_all('div.g')
                for res in results:
                    try:
                        title_elem = res.query_selector('h3')
                        link_elem = res.query_selector('a')
                        snippet_elem = res.query_selector('div.VwiC3b')
                        
                        if title_elem and link_elem:
                            title = title_elem.inner_text()
                            link = link_elem.get_attribute('href')
                            snippet = snippet_elem.inner_text() if snippet_elem else ""
                            
                            # Extract potential username from link
                            username = "Unknown"
                            if "twitter.com/" in link or "x.com/" in link:
                                username = link.split("/")[-1].split("?")[0]
                            elif "instagram.com/" in link:
                                username = link.split("/")[-1].split("/")[0].split("?")[0]
                            
                            all_leads.append({
                                "Platform": "Google Discovery",
                                "Username": username,
                                "Name": title,
                                "Bio": snippet,
                                "Link": link,
                                "Niche": query
                            })
                    except Exception as e:
                        print(f"Error parsing result: {e}")
                
                # Try to go to next page
                next_btn = page.query_selector('a#pnnext')
                if next_btn:
                    next_btn.click()
                    time.sleep(3)
                else:
                    break
        
        if all_leads:
            df = pd.DataFrame(all_leads)
            df.drop_duplicates(subset=["Link"], inplace=True)
            df.to_csv(OUTPUT_FILE, index=False)
            print(f"Google Dorking complete. {len(df)} leads saved to {OUTPUT_FILE}")
        
        browser.close()

if __name__ == "__main__":
    google_dork_scrape()
