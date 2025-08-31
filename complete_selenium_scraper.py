# complete_selenium_scraper.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
import time
from bs4 import BeautifulSoup
import re

print("🎬 ENHANCED IMDb SCRAPER - GETTING COMPLETE DATA")

def setup_driver():
    """Setup Chrome WebDriver with improved settings"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Remove this line if you want to see the browser
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        return driver
    except Exception as e:
        print(f"❌ ChromeDriver error: {e}")
        return None

def scrape_complete_imdb_data():
    """Scrape IMDb with complete data extraction"""
    driver = setup_driver()
    if not driver:
        return None
    
    movies_data = []
    
    try:
        # Use a reliable IMDb URL that has all data fields
        url = "https://www.imdb.com/search/title/?title_type=feature&release_date=2024-01-01,2024-12-31"
        print("🌐 Navigating to IMDb Most Popular Movies...")
        driver.get(url)
        
        # Wait for page to load completely
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CLASS_NAME, "ipc-metadata-list-summary-item"))
        )
        time.sleep(3)
        
        # Get page source
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Find all movie items
        movie_items = soup.find_all('li', class_='ipc-metadata-list-summary-item')
        print(f"Found {len(movie_items)} movie items")
        
        for i, item in enumerate(movie_items[:50]):  # Get first 50 movies
            try:
                # 1. MOVIE NAME
                name_elem = item.find('h3', class_='ipc-title__text')
                name = name_elem.text.strip() if name_elem else f"Movie_{i+1}"
                
                # 2. GENRE - We need to visit individual movie pages for this
                genre = "N/A"
                
                # 3. RATINGS
                rating_elem = item.find('span', class_='ipc-rating-star')
                if rating_elem:
                    rating_text = rating_elem.text.strip()
                    rating = rating_text.split()[0] if rating_text else "N/A"
                else:
                    rating = "N/A"
                
                # 4. VOTING COUNTS
                votes_elem = item.find('span', class_='ipc-rating-star--voteCount')
                if votes_elem:
                    votes_text = votes_elem.text.strip()
                    votes = votes_text.replace('(', '').replace(')', '') if votes_text else "N/A"
                else:
                    votes = "N/A"
                
                # 5. DURATION - We need to visit individual pages for this too
                duration = "N/A"
                
                # 6. GET COMPLETE DATA BY VISITING MOVIE PAGES
                movie_link_elem = item.find('a', class_='ipc-title-link-wrapper')
                if movie_link_elem and movie_link_elem.get('href'):
                    try:
                        movie_url = "https://www.imdb.com" + movie_link_elem['href']
                        driver.get(movie_url)
                        time.sleep(2)  # Wait for movie page to load
                        
                        # Parse movie detail page
                        movie_soup = BeautifulSoup(driver.page_source, 'html.parser')
                        
                        # Extract genre from detail page
                        genre_elems = movie_soup.find_all('a', class_='ipc-chip ipc-chip--on-baseAlt')
                        if genre_elems:
                            genre = ', '.join([g.text.strip() for g in genre_elems[:3]])
                        
                        # Extract duration from detail page
                        duration_elem = movie_soup.find('li', {'data-testid': 'title-techspec_runtime'})
                        if duration_elem:
                            duration_div = duration_elem.find('div', class_='ipc-metadata-list-item__content-container')
                            if duration_div:
                                duration = duration_div.text.strip()
                        
                        # Go back to main list
                        driver.back()
                        time.sleep(2)
                        
                    except Exception as e:
                        print(f"⚠️ Could not get details for {name}: {e}")
                        # Continue with basic data
                
                # Add to movies data
                movies_data.append({
                    'Movie Name': name,
                    'Genre': genre,
                    'Ratings': rating,
                    'Voting Counts': votes,
                    'Duration': duration
                })
                
                print(f"✅ {i+1}. {name} | Rating: {rating} | Votes: {votes}")
                
            except Exception as e:
                print(f"❌ Error processing movie {i+1}: {e}")
                continue
        
        return movies_data
        
    except Exception as e:
        print(f"❌ Scraping error: {e}")
        return None
    finally:
        driver.quit()

# Execute scraping
print("🚀 Starting complete data scraping...")
movies_data = scrape_complete_imdb_data()

if movies_data:
    # Create DataFrame
    df = pd.DataFrame(movies_data)
    
    # Clean and convert data types
    df['Ratings'] = pd.to_numeric(df['Ratings'], errors='coerce')
    df['Voting Counts'] = pd.to_numeric(df['Voting Counts'], errors='coerce')
    
    # Save to CSV
    df.to_csv('imdb_2024_complete_movies.csv', index=False)
    print(f"🎉 Success! Saved {len(df)} movies with complete data")
    
    # Display the data
    print("\n📊 COMPLETE MOVIE DATA:")
    print(df[['Movie Name', 'Genre', 'Ratings', 'Voting Counts', 'Duration']].to_string(index=False))
    
    # Data quality check
    print(f"\n📈 DATA QUALITY REPORT:")
    print(f"Movies with ratings: {df['Ratings'].notna().sum()}")
    print(f"Movies with vote counts: {df['Voting Counts'].notna().sum()}")
    print(f"Movies with duration: {df['Duration'].notna().sum()}")
    print(f"Movies with genre: {df['Genre'].ne('N/A').sum()}")
    
else:
    print("❌ Failed to scrape data. Please check:")
    print("1. Internet connection")
    print("2. ChromeDriver installation")
    print("3. Try again later (IMDb might be blocking requests)")