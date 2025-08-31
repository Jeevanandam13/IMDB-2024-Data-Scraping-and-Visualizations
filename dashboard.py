# step5_dashboard.py
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
import re

# Step 1: Set up the page
st.set_page_config(page_title="IMDb 2024 Movies Dashboard", layout="wide")

# Step 2: Load data from SQL database
@st.cache_data
def load_movie_data():
    try:
        # Connect to SQLite database
        conn = sqlite3.connect('imdb_movies.db')
        
        # Check what tables exist in the database
        table_query = "SELECT name FROM sqlite_master WHERE type='table';"
        tables = pd.read_sql_query(table_query, conn)
        st.sidebar.write("Database tables:", tables['name'].tolist())
        
        # Load the main movies table
        query = "SELECT * FROM movies"
        movies_df = pd.read_sql_query(query, conn)
        
        st.sidebar.write("Raw columns from DB:", movies_df.columns.tolist())
        
        # Map database columns to expected names
        column_mapping = {}
        for col in movies_df.columns:
            col_lower = col.lower()
            if 'movie' in col_lower or 'name' in col_lower or 'title' in col_lower:
                column_mapping[col] = 'title'
            elif 'genre' in col_lower:
                column_mapping[col] = 'genre'
            elif 'rating' in col_lower:
                column_mapping[col] = 'rating'
            elif 'vote' in col_lower:
                column_mapping[col] = 'votes'
            elif 'duration' in col_lower:
                column_mapping[col] = 'duration'
        
        movies_df = movies_df.rename(columns=column_mapping)
        
        # Ensure we have the required columns
        required_columns = ['title', 'genre', 'rating', 'votes', 'duration']
        for col in required_columns:
            if col not in movies_df.columns:
                st.sidebar.error(f"Missing required column: {col}")
                # Create sample data as fallback
                return create_sample_data()
        
        # Select only the columns we need
        movies_df = movies_df[required_columns]
        
        conn.close()
        
        # Clean the data
        movies_df = movies_df.dropna()
        movies_df['rating'] = pd.to_numeric(movies_df['rating'], errors='coerce')
        movies_df['votes'] = pd.to_numeric(movies_df['votes'], errors='coerce')
        movies_df['duration'] = pd.to_numeric(movies_df['duration'], errors='coerce')
        
        # Remove any rows with invalid data
        movies_df = movies_df[
            (movies_df['rating'] >= 0) & 
            (movies_df['rating'] <= 10) &
            (movies_df['votes'] >= 0) &
            (movies_df['duration'] > 0)
        ]
        
        st.sidebar.write(f"Successfully loaded {len(movies_df)} movies from database")
        return movies_df
        
    except Exception as e:
        st.sidebar.error(f"Error loading data from database: {str(e)}")
        # Fallback to sample data
        return create_sample_data()

def create_sample_data():
    """Create sample data as fallback"""
    np.random.seed(42)
    genres = ['Action', 'Drama', 'Comedy', 'Thriller', 'Action Epic', 'Sci-Fi', 'Horror']
    
    movies = []
    for i in range(1, 51):
        movie = {
            'title': f'Movie {i}',
            'genre': np.random.choice(genres),
            'rating': round(np.random.uniform(5.0, 9.5), 1),
            'votes': np.random.randint(1000, 500000),
            'duration': np.random.randint(80, 180)
        }
        movies.append(movie)
    
    return pd.DataFrame(movies)

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    st.session_state.filtered_movies = pd.DataFrame()
    st.session_state.selected_genres = ['All']
    st.session_state.rating_range = (0.0, 10.0)
    st.session_state.votes_range = (0, 1000000)
    st.session_state.duration_choice = "All"

# Load the data
movies_df = load_movie_data()

# Display debug info in sidebar
st.sidebar.header("Debug Info")
st.sidebar.write(f"Total movies loaded: {len(movies_df)}")
if not movies_df.empty:
    st.sidebar.write("First few movies:", movies_df.head(3))
    st.sidebar.write("Columns:", movies_df.columns.tolist())

# Step 3: Create the sidebar with filters
with st.sidebar:
    st.header("Filter Options")
    
    # Genre filter
    all_genres = ['All'] + sorted(movies_df['genre'].unique().tolist())
    selected_genres = st.multiselect(
        "Select Genres:",
        options=all_genres,
        default=st.session_state.selected_genres
    )
    
    # Rating filter - FIXED: Added proper label
    rating_range = st.slider(
        "IMDb Rating:",
        min_value=0.0,
        max_value=10.0,
        value=st.session_state.rating_range,
        step=0.1
    )
    
    # Votes filter - FIXED: Added proper label
    votes_range = st.slider(
        "Voting Counts:",
        min_value=int(movies_df['votes'].min()) if not movies_df.empty else 0,
        max_value=int(movies_df['votes'].max()) if not movies_df.empty else 1000000,
        value=st.session_state.votes_range,
        step=1000
    )
    
    # Duration filter
    duration_options = {
        "All": (0, 300),
        "Short (< 2 hrs)": (0, 120),
        "Medium (2-3 hrs)": (120, 180),
        "Long (> 3 hrs)": (180, 300)
    }
    duration_choice = st.selectbox(
        "Duration:",
        options=list(duration_options.keys()),
        index=list(duration_options.keys()).index(st.session_state.duration_choice) if st.session_state.duration_choice in duration_options else 0
    )
    min_duration, max_duration = duration_options[duration_choice]
    
    # Apply filters button
    if st.button("Apply Filters"):
        st.session_state.selected_genres = selected_genres
        st.session_state.rating_range = rating_range
        st.session_state.votes_range = votes_range
        st.session_state.duration_choice = duration_choice
        
        # Apply genre filter
        if 'All' not in selected_genres and selected_genres:
            genre_filter = movies_df['genre'].isin(selected_genres)
        else:
            genre_filter = pd.Series([True] * len(movies_df))
        
        # Apply rating filter
        rating_filter = (movies_df['rating'] >= rating_range[0]) & (movies_df['rating'] <= rating_range[1])
        
        # Apply votes filter
        votes_filter = (movies_df['votes'] >= votes_range[0]) & (movies_df['votes'] <= votes_range[1])
        
        # Apply duration filter
        duration_filter = (movies_df['duration'] >= min_duration) & (movies_df['duration'] <= max_duration)
        
        # Combine all filters
        filtered_df = movies_df[genre_filter & rating_filter & votes_filter & duration_filter]
        st.session_state.filtered_movies = filtered_df
        
        st.sidebar.success(f"Found {len(filtered_df)} movies matching filters")

# Initialize filtered_movies if not set
if st.session_state.filtered_movies.empty:
    st.session_state.filtered_movies = movies_df.copy()

# Step 4: Display dashboard header
st.title("IMDb 2024 Movies Dashboard")

# Check if we have data
if movies_df.empty:
    st.error("❌ No movies loaded from database. Please check:")
    st.write("1. Run steps 1-4 first to create the database")
    st.write("2. Check if 'imdb_movies.db' file exists")
    st.write("3. Verify the database has data in the 'movies' table")
else:
    st.success(f"✅ Loaded {len(movies_df)} movies from database")

# Step 5: Display overview metrics
st.header("Overview")
col1, col2, col3, col4 = st.columns(4)

filtered_movies = st.session_state.filtered_movies
total_movies = len(filtered_movies)

with col1:
    st.metric("Total Movies", total_movies)
with col2:
    avg_rating = filtered_movies['rating'].mean() if total_movies > 0 else 0
    st.metric("Avg Rating", f"{avg_rating:.2f}")
with col3:
    total_votes = filtered_movies['votes'].sum() if total_movies > 0 else 0
    st.metric("Total Votes", f"{total_votes:,}")
with col4:
    avg_duration = filtered_movies['duration'].mean() if total_movies > 0 else 0
    st.metric("Avg Duration", f"{avg_duration:.1f} mins")

# Show message if no movies after filtering
if total_movies == 0 and not movies_df.empty:
    st.warning("No movies match the current filters. Try adjusting your filter settings.")

# Step 6: Create visualizations tabs
st.header("Visualizations")
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Top Movies", "Genre Analysis", "Ratings", "Filtered Data", "Data Summary"])

with tab1:
    st.subheader("Top 10 by Rating")
    if total_movies > 0:
        top_rated = filtered_movies.nlargest(10, 'rating')[['title', 'rating', 'votes', 'genre']]
        st.dataframe(top_rated)
    else:
        st.warning("No movies found with current filters")
    
    st.subheader("Top 10 by Votes")
    if total_movies > 0:
        top_voted = filtered_movies.nlargest(10, 'votes')[['title', 'votes', 'rating', 'genre']]
        st.dataframe(top_voted)
    else:
        st.warning("No movies found with current filters")

with tab2:
    st.subheader("Genre Analysis")
    if total_movies > 0:
        genre_counts = filtered_movies['genre'].value_counts()
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.bar(genre_counts.index, genre_counts.values)
        ax.set_xlabel('Genre')
        ax.set_ylabel('Count')
        ax.set_title('Number of Movies by Genre')
        plt.xticks(rotation=45)
        st.pyplot(fig)
    else:
        st.warning("No movies found with current filters")

with tab3:
    st.subheader("Rating Distribution")
    if total_movies > 0:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(filtered_movies['rating'], bins=10, edgecolor='black', alpha=0.7)
        ax.set_xlabel('Rating')
        ax.set_ylabel('Count')
        ax.set_title('Distribution of Movie Ratings')
        st.pyplot(fig)
    else:
        st.warning("No movies found with current filters")

with tab4:
    st.subheader("Filtered Movie Data")
    if total_movies > 0:
        st.dataframe(filtered_movies)
    else:
        st.warning("No movies found with current filters")

with tab5:
    st.subheader("Data Summary")
    if not movies_df.empty:
        st.write("**Dataset Overview:**")
        st.write(f"- Total movies in database: {len(movies_df)}")
        st.write(f"- Filtered movies: {len(filtered_movies)}")
        st.write(f"- Unique genres: {len(movies_df['genre'].unique())}")
        
        st.write("**Column Information:**")
        col_info = pd.DataFrame({
            'Column': movies_df.columns,
            'Non-Null Count': movies_df.notnull().sum(),
            'Data Type': movies_df.dtypes
        })
        st.dataframe(col_info)
        
        st.write("**Basic Statistics:**")
        st.dataframe(movies_df.describe())
    else:
        st.warning("No movies data available")

# Add some custom CSS to improve appearance
st.markdown("""
<style>
    .stMetric {
        background-color: #0e1117;
        border: 1px solid #262730;
        padding: 10px;
        border-radius: 5px;
        text-align: center;
    }
    .stMetric label {
        font-weight: bold;
        color: #f63366;
    }
</style>
""", unsafe_allow_html=True)