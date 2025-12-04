# Modern Weather App 🌦️

A beautiful, feature-rich weather application built with Flask and Vanilla JavaScript. It features a glassmorphism UI, dynamic backgrounds based on weather conditions, and full support for English, French, and Arabic (RTL).

![Weather App Screenshot](https://images.unsplash.com/photo-1592210454132?q=80&w=1920&auto=format&fit=crop)

## ✨ Features

- **Real-time Weather Data**: Fetches accurate weather info using OpenWeatherMap API.
- **Dynamic Backgrounds**: Background images change automatically based on current weather conditions (e.g., "dramatic storm", "sunny beach") using the Unsplash API.
- **Geolocation Support**: Get weather for your current location with a single click.
- **Multi-language Support**: 
  - 🇬🇧 English
  - 🇫🇷 French
  - 🇸🇦 Arabic (with full RTL layout & Cairo font support)
- **Automatic Translation**: City and country names are automatically translated to Arabic using `deep-translator`.
- **Image Caching**: Server-side caching to optimize API usage and performance.
- **Responsive Design**: Looks great on desktop and mobile devices.

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **Frontend**: HTML5, CSS3 (Glassmorphism), JavaScript (Vanilla)
- **APIs**: 
  - OpenWeatherMap (Weather data)
  - Unsplash (Background images)
- **Libraries**: `requests`, `python-dotenv`, `pycountry`, `deep-translator`

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/weather-app.git
   cd weather-app
   ```

2. **Create a virtual environment**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Environment Variables**
   Create a `.env` file in the root directory and add your API keys:
   ```env
   OPENWEATHER_API_KEY=your_openweather_api_key
   UNSPLASH_ACCESS_KEY=your_unsplash_access_key
   FLASK_SECRET_KEY=your_secret_key
   ```

5. **Run the Application**
   ```bash
   python app.py
   ```
   Open your browser and navigate to `http://127.0.0.1:5000`

## 🔑 API Keys

You will need to obtain free API keys from:
1. **OpenWeatherMap**: [https://openweathermap.org/api](https://openweathermap.org/api)
2. **Unsplash**: [https://unsplash.com/developers](https://unsplash.com/developers)

## 📦 Deployment

### Deploy to Vercel

1. Install Vercel CLI: `npm i -g vercel`
2. Run `vercel` in the project directory.
3. Set up your environment variables in the Vercel dashboard.

### Deploy to Render/Heroku

1. Create a `Procfile`:
   ```
   web: gunicorn app:app
   ```
2. Push to your repository and connect it to your hosting provider.

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
