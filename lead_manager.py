import pandas as pd
import glob
import os

def merge_and_clean_leads():
    # Find all CSV files in the directory
    csv_files = glob.glob("leads_*.csv")
    if not csv_files:
        print("No lead files found to merge.")
        return

    dfs = []
    for f in csv_files:
        try:
            df = pd.read_csv(f)
            # Detect platform from filename
            platform = "Unknown"
            if "twitter" in f.lower() or "x.com" in f.lower():
                platform = "Twitter/X"
            elif "instagram" in f.lower() or "ig" in f.lower():
                platform = "Instagram"
            elif "linkedin" in f.lower():
                platform = "LinkedIn"
            elif "google" in f.lower() or "dork" in f.lower():
                platform = "Google Discovery"
            
            # Add Platform column if missing
            if "Platform" not in df.columns:
                df["Platform"] = platform
            
            dfs.append(df)
            print(f"Loaded {len(df)} leads from {f} (Platform: {platform})")
        except Exception as e:
            print(f"Error loading {f}: {e}")

    if not dfs:
        return

    # Merge into one DataFrame
    master_df = pd.concat(dfs, ignore_index=True)

    # Initial count
    initial_count = len(master_df)

    # Clean Username
    if 'Username' in master_df.columns:
        master_df['Username'] = master_df['Username'].astype(str).str.lower().str.strip()
        # Remove @ prefix for consistency
        master_df['Username'] = master_df['Username'].str.replace('@', '', regex=False)
        
    # Deduplicate by Username and Platform (same user on diff platforms is fine, but same user on same platform is dupe)
    master_df.drop_duplicates(subset=['Username', 'Platform'], inplace=True)

    # Ensure all required columns exist
    required_cols = ['Platform', 'Username', 'Name', 'Bio', 'Link', 'Niche']
    for col in required_cols:
        if col not in master_df.columns:
            master_df[col] = ""

    # Sort
    master_df = master_df[required_cols] # Keep only relevant columns in specific order
    
    # Final count
    final_count = len(master_df)

    # Save to master file
    master_df.to_csv("master_leads.csv", index=False)
    print(f"Successfully merged {initial_count} leads into {final_count} unique leads in master_leads.csv")

if __name__ == "__main__":
    merge_and_clean_leads()
