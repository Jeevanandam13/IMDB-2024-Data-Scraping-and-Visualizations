# store_in_sql.py
import pandas as pd
import sqlite3
from sqlalchemy import create_engine

print("🗄️ Storing data in SQL database...")

# Load the merged data
df = pd.read_csv("imdb_2024_all_genres_merged.csv")

# Clean and prepare data
df['Ratings'] = pd.to_numeric(df['Ratings'], errors='coerce')
df['Voting Counts'] = pd.to_numeric(df['Voting Counts'], errors='coerce')

# Extract duration in minutes
def extract_duration_minutes(duration_str):
    if pd.isna(duration_str) or duration_str == "N/A":
        return None
    try:
        if 'min' in duration_str:
            return int(duration_str.replace(' min', ''))
        elif 'h' in duration_str:
            parts = duration_str.split('h')
            hours = int(parts[0].strip())
            minutes = int(parts[1].replace('min', '').strip()) if len(parts) > 1 else 0
            return hours * 60 + minutes
        return None
    except:
        return None

df['Duration_Minutes'] = df['Duration'].apply(extract_duration_minutes)
df['Duration_Hours'] = df['Duration_Minutes'] / 60

# Create SQLite database
conn = sqlite3.connect('imdb_movies.db')

# Store data in SQL
df.to_sql('movies', conn, if_exists='replace', index=False,
          dtype={
              'Movie Name': 'TEXT',
              'Genre': 'TEXT',
              'Ratings': 'REAL',
              'Voting Counts': 'INTEGER',
              'Duration': 'TEXT',
              'Duration_Minutes': 'INTEGER',
              'Duration_Hours': 'REAL',
              'Source_Genre_File': 'TEXT'
          })

print("✅ Data successfully stored in SQLite database: imdb_movies.db")
print(f"📊 Total records: {len(df)}")

# Create additional table for genre analysis
genre_df = df.copy()
genre_df['Genre'] = genre_df['Genre'].str.split(', ')
genre_df = genre_df.explode('Genre')
genre_df.to_sql('movies_by_genre', conn, if_exists='replace', index=False)

conn.close()
print("✅ Genre breakdown table created")