from ntscraper import Nitter
import pandas as pd
import os

# Configuration
SEARCH_QUERIES = [
    "esports team",
    "crypto launch",
    "casino platform",
    "web3"
]

MIN_FOLLOWERS = 1000
MAX_FOLLOWERS = 25000
OUTPUT_FILE = "leads_twitter_free.csv"

def scrape_free_leads(queries):
    nitter = Nitter()
    all_leads = []

    for query in queries:
        print(f"Searching for: {query} via Nitter instances...")
        try:
            # ntscraper uses Nitter instances to bypass login
            results = nitter.get_tweets(query, mode='term', number=100)
            
            for tweet in results['tweets']:
                user = tweet['user']
                username = user['username']
                
                # Nitter results usually have follower counts
                # Let's verify if user info is available
                user_info = nitter.get_profile_info(username)
                if not user_info: continue
                
                followers = user_info['stats']['followers']
                
                if MIN_FOLLOWERS <= followers <= MAX_FOLLOWERS:
                    all_leads.append({
                        "Name": user['name'],
                        "Username": username,
                        "Followers": followers,
                        "Bio": user_info['bio'],
                        "Link": user_info['website'],
                        "Niche": query
                    })
                    print(f"Found Free Lead: {username} ({followers} followers)")
        except Exception as e:
            print(f"Error scraping {query}: {e}")

    if all_leads:
        df = pd.DataFrame(all_leads)
        df.drop_duplicates(subset=["Username"], inplace=True)
        df.to_csv(OUTPUT_FILE, index=False)
        print(f"Free Scraping complete. {len(df)} leads saved to {OUTPUT_FILE}")
    else:
        print("No leads found or error occurred.")

if __name__ == "__main__":
    scrape_free_leads(SEARCH_QUERIES)
