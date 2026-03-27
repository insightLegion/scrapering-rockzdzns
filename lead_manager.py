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
            dfs.append(df)
            print(f"Loaded {len(df)} leads from {f}")
        except Exception as e:
            print(f"Error loading {f}: {e}")

    if not dfs:
        return

    # Merge into one DataFrame
    master_df = pd.concat(dfs, ignore_index=True)

    # Initial count
    initial_count = len(master_df)

    # Deduplicate by Username (case-insensitive)
    master_df['Username'] = master_df['Username'].str.lower().str.strip()
    master_df.drop_duplicates(subset=['Username'], inplace=True)

    # Sort by Follower count (descending)
    if 'Followers' in master_df.columns:
        master_df.sort_values(by='Followers', ascending=False, inplace=True)

    # Final count
    final_count = len(master_df)

    # Save to master file
    master_df.to_csv("master_leads.csv", index=False)
    print(f"Successfully merged {initial_count} leads into {final_count} unique leads in master_leads.csv")

if __name__ == "__main__":
    merge_and_clean_leads()
