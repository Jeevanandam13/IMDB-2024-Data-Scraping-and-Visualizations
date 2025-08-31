# merge_genre_files.py
import pandas as pd
import glob

print("🔗 Merging all genre CSV files into single DataFrame...")

# Find all genre CSV files
genre_files = glob.glob("imdb_2024_*_movies.csv")
print(f"Found {len(genre_files)} genre CSV files")

# Read and combine all files
combined_dfs = []
for file in genre_files:
    try:
        df_genre = pd.read_csv(file)
        
        # Add a column to track which genre file this came from
        genre_name = file.replace('imdb_2024_', '').replace('_movies.csv', '')
        df_genre['Source_Genre_File'] = genre_name.replace('_', ' ').title()
        
        combined_dfs.append(df_genre)
        print(f"✅ Added {len(df_genre)} movies from {file}")
        
    except Exception as e:
        print(f"❌ Error reading {file}: {e}")
        continue

# Combine all DataFrames
if combined_dfs:
    merged_df = pd.concat(combined_dfs, ignore_index=True)
    
    # Remove duplicates (same movie might be in multiple genre files)
    initial_count = len(merged_df)
    merged_df = merged_df.drop_duplicates(subset=['Movie Name'])
    duplicates_removed = initial_count - len(merged_df)
    
    print(f"📊 Total movies before deduplication: {initial_count}")
    print(f"🧹 Removed {duplicates_removed} duplicate movies")
    print(f"🎯 Final unique movie count: {len(merged_df)}")
    
    # Save the merged DataFrame
    merged_df.to_csv("imdb_2024_all_genres_merged.csv", index=False)
    print("💾 Saved merged data to: imdb_2024_all_genres_merged.csv")
    
    # Display sample
    print("\n👀 Sample of merged data:")
    print(merged_df[['Movie Name', 'Genre', 'Ratings', 'Source_Genre_File']].head(10).to_string(index=False))
    
else:
    print("❌ No genre files found to merge")