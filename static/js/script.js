document.addEventListener('DOMContentLoaded', () => {
    const cityInput = document.getElementById('city-input');
    const locationBtn = document.getElementById('location-btn');
    const langSelect = document.getElementById('lang-select');
    const weatherContainer = document.getElementById('weather-container');
    const loading = document.getElementById('loading');
    const errorMessage = document.getElementById('error-message');
    const bgImage = document.getElementById('bg-image');

    let currentLang = 'en';

    // Load translations
    async function loadTranslations(lang) {
        try {
            const response = await fetch(`/static/locales/${lang}.json`);
            const translations = await response.json();

            document.querySelectorAll('[data-i18n]').forEach(el => {
                const key = el.getAttribute('data-i18n');
                if (translations[key]) {
                    if (el.tagName === 'INPUT') {
                        el.placeholder = translations[key];
                    } else {
                        el.textContent = translations[key];
                    }
                }
            });

            // Handle title attributes
            document.querySelectorAll('[data-i18n-title]').forEach(el => {
                const key = el.getAttribute('data-i18n-title');
                if (translations[key]) {
                    el.title = translations[key];
                }
            });

            // Set RTL for Arabic
            if (lang === 'ar') {
                document.documentElement.setAttribute('dir', 'rtl');
            } else {
                document.documentElement.setAttribute('dir', 'ltr');
            }
        } catch (error) {
            console.error('Error loading translations:', error);
        }
    }

    // Format time from Unix timestamp
    function formatTime(timestamp) {
        const date = new Date(timestamp * 1000);
        return date.toLocaleTimeString(currentLang === 'ar' ? 'ar-EG' : 'en-US', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    // Fetch weather data by city
    async function fetchWeather(city) {
        showLoading();
        try {
            const response = await fetch(`/api/weather?city=${city}&lang=${currentLang}`);
            const data = await response.json();

            if (response.ok) {
                updateUI(data);
                fetchBackground(data.weather[0].main, data.weather[0].description);
            } else {
                showError(data.error || 'City not found');
            }
        } catch (error) {
            showError('Network error');
        } finally {
            hideLoading();
        }
    }

    // Fetch weather data by coordinates
    async function fetchWeatherByCoords(lat, lon) {
        showLoading();
        try {
            const response = await fetch(`/api/weather-by-coords?lat=${lat}&lon=${lon}&lang=${currentLang}`);
            const data = await response.json();

            if (response.ok) {
                updateUI(data);
                fetchBackground(data.weather[0].main, data.weather[0].description);
            } else {
                showError(data.error || 'Location not found');
            }
        } catch (error) {
            showError('Network error');
        } finally {
            hideLoading();
        }
    }

    // Fetch background image based on weather condition
    async function fetchBackground(weatherMain, weatherDesc) {
        console.log('Fetching background for:', weatherMain, weatherDesc);
        try {
            const response = await fetch(`/api/background?weather_main=${weatherMain}&weather_desc=${weatherDesc}`);
            const data = await response.json();

            console.log('Background API response:', data);

            if (data.url) {
                console.log('Setting background image to:', data.url);
                if (data.cached) {
                    console.log('(Using cached image)');
                }
                bgImage.style.backgroundImage = `url('${data.url}')`;
            } else {
                console.error('No URL in response');
            }
        } catch (error) {
            console.error('Error fetching background:', error);
        }
    }

    function updateUI(data) {
        weatherContainer.classList.remove('hidden');
        errorMessage.classList.add('hidden');

        // Keep city/country names in original language (not translated)
        document.getElementById('city-name').textContent = `${data.name}, ${data.sys.country_name || data.sys.country}`;
        document.getElementById('weather-desc').textContent = data.weather[0].description;
        document.getElementById('temperature').textContent = Math.round(data.main.temp);
        document.getElementById('feels-like').textContent = `${Math.round(data.main.feels_like)}°`;
        document.getElementById('wind-speed').textContent = `${data.wind.speed} km/h`;
        document.getElementById('humidity').textContent = `${data.main.humidity}%`;
        document.getElementById('pressure').textContent = `${data.main.pressure} hPa`;

        // Visibility (convert from meters to kilometers)
        const visibilityKm = data.visibility ? (data.visibility / 1000).toFixed(1) : '--';
        document.getElementById('visibility').textContent = `${visibilityKm} km`;

        // Sunrise and sunset
        document.getElementById('sunrise').textContent = formatTime(data.sys.sunrise);
        document.getElementById('sunset').textContent = formatTime(data.sys.sunset);

        const iconCode = data.weather[0].icon;
        document.getElementById('w-icon').src = `https://openweathermap.org/img/wn/${iconCode}@4x.png`;
    }

    function showLoading() {
        loading.classList.remove('hidden');
        weatherContainer.classList.add('hidden');
        errorMessage.classList.add('hidden');
    }

    function hideLoading() {
        loading.classList.add('hidden');
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.classList.remove('hidden');
        weatherContainer.classList.add('hidden');
    }

    // Event Listeners
    cityInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            fetchWeather(cityInput.value);
        }
    });

    locationBtn.addEventListener('click', () => {
        if (navigator.geolocation) {
            showLoading();
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    const { latitude, longitude } = position.coords;
                    fetchWeatherByCoords(latitude, longitude);
                },
                (error) => {
                    hideLoading();
                    let errorMsg = 'Unable to get your location';
                    if (error.code === error.PERMISSION_DENIED) {
                        errorMsg = 'Location permission denied. Please enable location access.';
                    } else if (error.code === error.POSITION_UNAVAILABLE) {
                        errorMsg = 'Location information unavailable.';
                    } else if (error.code === error.TIMEOUT) {
                        errorMsg = 'Location request timed out.';
                    }
                    showError(errorMsg);
                }
            );
        } else {
            showError('Geolocation is not supported by your browser');
        }
    });

    langSelect.addEventListener('change', (e) => {
        currentLang = e.target.value;
        loadTranslations(currentLang);
        // Refresh weather display with current data if available
        if (cityInput.value) {
            fetchWeather(cityInput.value);
        }
    });

    // Initial load
    loadTranslations(currentLang);
    fetchWeather('London');
});
