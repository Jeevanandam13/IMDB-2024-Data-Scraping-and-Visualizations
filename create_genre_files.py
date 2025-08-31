# create_genre_files.py
import pandas as pd
import re

# Load your scraped data
df = pd.read_csv('imdb_2024_complete_movies.csv')

print("🎭 Creating genre-wise CSV files...")

# Extract all unique genres from the data
all_genres = set()
for genres in df['Genre']:
    if pd.notna(genres) and genres != "N/A":
        # Split genres by comma and clean them
        genre_list = [g.strip() for g in str(genres).split(',')]
        all_genres.update(genre_list)

print(f"Found {len(all_genres)} unique genres")

# Create CSV for each genre
created_files = []
for genre in all_genres:
    try:
        # Filter movies that contain this genre
        genre_movies = df[df['Genre'].str.contains(genre, case=False, na=False)]
        
        if len(genre_movies) > 0:
            # Create safe filename (remove special characters)
            safe_genre_name = re.sub(r'[^\w\s]', '', genre).strip().replace(' ', '_')
            filename = f"imdb_2024_{safe_genre_name}_movies.csv"
            
            # Save to CSV
            genre_movies.to_csv(filename, index=False)
            created_files.append((genre, len(genre_movies), filename))
            
            print(f"✅ {genre}: {len(genre_movies)} movies -> {filename}")
            
    except Exception as e:
        print(f"⚠️ Error creating {genre} file: {e}")
        continue

print(f"\n🎉 Created {len(created_files)} genre CSV files!")