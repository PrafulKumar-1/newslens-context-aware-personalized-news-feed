import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from geopy.geocoders import Nominatim
from datetime import datetime, timedelta

# Synthetic User Data
user_interests = {
    'user1': ['technology', 'artificial intelligence', 'space exploration'],
    'user2': ['sports', 'football', 'basketball'],
    'user3': ['politics', 'economics', 'international relations']
}

user_locations = {
    'user1': 'San Francisco, CA',
    'user2': 'New York, NY',
    'user3': 'Washington, DC'
}

# Synthetic News Article Data
news_articles = pd.DataFrame({
    'article_id': ['1', '2', '3', '4', '5', '6'],
    'title': ['New AI Model Released', 'Local Sports Team Wins Championship', 'Economic Policy Changes Announced',
              'SpaceX Launches New Rocket', 'International Trade Agreement Signed', 'Basketball Season Preview'],
    'content': ['A new artificial intelligence model has been released by Google.',
                'The local sports team won the championship after a thrilling game.',
                'The government has announced significant changes to its economic policy.',
                'SpaceX successfully launched a new rocket into space.',
                'Several countries have signed a new international trade agreement.',
                'Preview of the upcoming basketball season.'],
    'category': ['technology', 'sports', 'politics', 'technology', 'politics', 'sports'],
    'location': ['Global', 'Local', 'National', 'Global', 'International', 'Local'],
    'publication_date': [datetime.now() - timedelta(days=1), datetime.now(), datetime.now() - timedelta(days=2),
                           datetime.now() - timedelta(days=3), datetime.now() - timedelta(days=4), datetime.now()]
})

def get_location_coordinates(location_name):
    geolocator = Nominatim(user_agent="news_recommender")
    location = geolocator.geocode(location_name)
    if location:
        return location.latitude, location.longitude
    else:
        return None, None

def calculate_location_relevance(user_location, article_location):
    if article_location == 'Global':
        return 1.0  # Globally relevant
    elif article_location == 'National' and user_location in ['Washington, DC']:
        return 0.8
    elif article_location == 'International':
        return 0.6
    elif article_location == 'Local':
        if user_location in ['San Francisco, CA'] and 'San Francisco' in article_location:
            return 0.9
        elif user_location in ['New York, NY'] and 'New York' in article_location:
            return 0.9
        elif user_location in ['Washington, DC'] and 'Washington' in article_location:
            return 0.9
        else:
            return 0.3 # Local article, but not in user's location
    else:
        return 0.0 # Unknown location

def recommend_articles(user_id, num_recommendations=3):
    user_interest_vectorizer = TfidfVectorizer()
    user_interest_matrix = user_interest_vectorizer.fit_transform([' '.join(user_interests[user_id])])

    article_vectorizer = TfidfVectorizer()
    article_matrix = article_vectorizer.fit_transform(news_articles['content'])

    # Calculate content-based similarity
    content_similarity = cosine_similarity(user_interest_matrix, article_matrix).flatten()

    # Incorporate location relevance
    user_location = user_locations[user_id]
    location_relevance = news_articles['location'].apply(lambda x: calculate_location_relevance(user_location, x))

    # Incorporate recency (articles published more recently are more relevant)
    time_decay = (datetime.now() - news_articles['publication_date']).dt.days
    recency_boost = np.exp(-time_decay / 7)  # Exponential decay, articles lose relevance over time

    # Combine relevance scores
    combined_relevance = content_similarity + 0.5 * location_relevance + 0.3 * recency_boost

    # Get top articles
    top_article_indices = combined_relevance.argsort()[-num_recommendations:][::-1]
    recommended_articles = news_articles.iloc[top_article_indices]

    return recommended_articles

# Example Usage
user_id = 'user1'
recommendations = recommend_articles(user_id)
print(f"Recommended articles for {user_id}:")
print(recommendations[['article_id', 'title', 'category', 'location']])