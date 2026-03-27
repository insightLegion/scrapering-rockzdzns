# Lead Generation System for Graphic Design Studio

This toolkit is designed to generate high-quality leads for an eSports, Crypto, and Gambling-focused graphic design studio.

## Setup
1. **Pip Install**: 
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

## Usage

### 1. Manual Scraper (X/Twitter) - Recommended
Uses Playwright to search for leads with specific follower counts (1k - 25k).
```bash
python twitter_scraper.py
```
*Note: A browser window will open. If you are not logged in, please log in manually. The script will wait for the search box to appear before starting.*

### 2. Free Scraper (X/Twitter) - No Login
Uses `ntscraper` (via Nitter) to find leads without needing an account.
```bash
python twitter_free_scraper.py
```
*Note: This depends on the availability of Nitter instances and can be slow/unstable but requires no login.*

### 3. Instagram Discovery - Template
A template for Instagram lead discovery. Instagram is very sensitive; manual discovery is integrated within the script's logic.
```bash
python instagram_discovery.py
```

### 4. Lead Manager (Merging & Deduplication)
After running any of the scrapers, use this to combine everything into one master list.
```bash
python lead_manager.py
```
*Output: `master_leads.csv` sorted by follower count.*

## Strategy Tips
- **Niches**: The scripts target `esports`, `crypto`, `gambling`. You can edit the `SEARCH_QUERIES` list in each script to add more.
- **Outreach**: Use the `Bio` and `Link` fields to personalize your cold DMs. A "Good Portfolio" is your strongest asset—embed it in your first message.
