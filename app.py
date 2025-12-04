import os
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import pycountry
from datetime import datetime, timedelta
from deep_translator import GoogleTranslator

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev_key')

OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')
UNSPLASH_ACCESS_KEY = os.getenv('UNSPLASH_ACCESS_KEY')

# Image cache: {weather_condition: {'url': str, 'expires': datetime}}
image_cache = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/weather')
def get_weather():
    city = request.args.get('city')
    lang = request.args.get('lang', 'en')
    
    if not city:
        return jsonify({'error': 'City is required'}), 400

    if not OPENWEATHER_API_KEY:
        return jsonify({'error': 'OpenWeather API key is missing'}), 500

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric&lang={lang}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        if response.status_code != 200:
            return jsonify({'error': data.get('message', 'Error fetching weather')}), response.status_code
            
        # Add full country name
        country_code = data['sys']['country']
        country = pycountry.countries.get(alpha_2=country_code)
        country_name = country.name if country else country_code
        
        # Translate city and country to Arabic if needed
        if lang == 'ar':
            try:
                translator = GoogleTranslator(source='auto', target='ar')
                data['name'] = translator.translate(data['name'])
                country_name = translator.translate(country_name)
            except Exception as e:
                print(f"Translation error: {e}")
                
        data['sys']['country_name'] = country_name
        
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/weather-by-coords')
def get_weather_by_coords():
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    lang = request.args.get('lang', 'en')
    
    if not lat or not lon:
        return jsonify({'error': 'Latitude and longitude are required'}), 400

    if not OPENWEATHER_API_KEY:
        return jsonify({'error': 'OpenWeather API key is missing'}), 500

    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric&lang={lang}"
    
    try:
        response = requests.get(url)
        data = response.json()
        
        if response.status_code != 200:
            return jsonify({'error': data.get('message', 'Error fetching weather')}), response.status_code
            
        # Add full country name
        country_code = data['sys']['country']
        country = pycountry.countries.get(alpha_2=country_code)
        country_name = country.name if country else country_code
        
        # Translate city and country to Arabic if needed
        if lang == 'ar':
            try:
                translator = GoogleTranslator(source='auto', target='ar')
                data['name'] = translator.translate(data['name'])
                country_name = translator.translate(country_name)
            except Exception as e:
                print(f"Translation error: {e}")
                
        data['sys']['country_name'] = country_name
        
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def get_weather_query(weather_main, weather_description):
    """Map OpenWeather conditions to descriptive scenic keywords for beautiful Unsplash images"""
    weather_main = weather_main.lower()
    
    # Map all OpenWeather condition groups to DESCRIPTIVE SCENIC KEYWORDS
    # Optimized for beautiful, high-quality landscape images
    weather_map = {
        # Group 2xx: Thunderstorm
        'thunderstorm': 'dramatic storm lightning',
        
        # Group 3xx: Drizzle
        'drizzle': 'gentle rain droplets',
        
        # Group 5xx: Rain
        'rain': 'rainy day nature',
        
        # Group 6xx: Snow
        'snow': 'snowy landscape winter',
        
        # Group 7xx: Atmosphere
        'mist': 'misty morning landscape',
        'smoke': 'atmospheric haze',
        'haze': 'hazy golden hour',
        'dust': 'dusty atmosphere',
        'fog': 'foggy forest morning',
        'sand': 'desert sandstorm',
        'ash': 'volcanic landscape',
        'squall': 'stormy weather',
        'tornado': 'dramatic storm',
        
        # Group 800: Clear
        'clear': 'blue sky sunshine',
        
        # Group 80x: Clouds
        'clouds': 'cloudy sky landscape',
    }
    
    return weather_map.get(weather_main, 'beautiful sky')

@app.route('/api/background')
def get_background():
    weather_main = request.args.get('weather_main', 'Clear')
    weather_desc = request.args.get('weather_desc', 'clear sky')
    
    # Get optimized search query
    query = get_weather_query(weather_main, weather_desc)
    print(f"[BACKGROUND] Weather: {weather_main}, Query: {query}")
    
    # Check cache first
    cache_key = weather_main.lower()
    if cache_key in image_cache:
        cached = image_cache[cache_key]
        if datetime.now() < cached['expires']:
            print(f"[BACKGROUND] Using cached image for {cache_key}")
            return jsonify({'url': cached['url'], 'cached': True})
        else:
            print(f"[BACKGROUND] Cache expired for {cache_key}")
            del image_cache[cache_key]
    
    if not UNSPLASH_ACCESS_KEY:
        print("[BACKGROUND] No Unsplash key, using fallback")
        return jsonify({'url': 'https://images.unsplash.com/photo-1592210454132-6391047f976c?q=80&w=1920&auto=format&fit=crop'}), 200

    url = f"https://api.unsplash.com/photos/random?query={query}&client_id={UNSPLASH_ACCESS_KEY}&orientation=landscape"
    print(f"[BACKGROUND] Requesting: {url}")
    
    try:
        response = requests.get(url)
        print(f"[BACKGROUND] Status: {response.status_code}")
        
        if response.status_code != 200:
            print(f"[BACKGROUND] Error response: {response.text}")
            return jsonify({'url': 'https://images.unsplash.com/photo-1592210454132-6391047f976c?q=80&w=1920&auto=format&fit=crop'}), 200
        
        data = response.json()
        image_url = data['urls']['regular']
        
        # Cache the image for 1 hour
        image_cache[cache_key] = {
            'url': image_url,
            'expires': datetime.now() + timedelta(hours=1)
        }
        
        print(f"[BACKGROUND] Success! Image URL: {image_url} (cached for 1 hour)")
        return jsonify({'url': image_url, 'credit': data['user']['name'], 'cached': False})
    except Exception as e:
        print(f"[BACKGROUND] Exception: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)
