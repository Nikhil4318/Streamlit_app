# Weather Web App 🌦️

Real-time weather web application built with **Open-Meteo** (no API key required). Includes both:
1. **Python / Streamlit version** (`weather_app.py`)
2. **Vercel static web version** (`vercel-app/`)

## Live Demo (Vercel)
🔗 **[https://vercel-app-mauve-beta.vercel.app](https://vercel-app-mauve-beta.vercel.app)**

## Features
- Search real-time weather for any city worldwide
- **Temperature Unit:** Celsius (`°C`) and Fahrenheit (`°F`)
- **Weather Data Source:** `Auto` and `Open-Meteo`
- Displays temperature, feels-like temperature, humidity, wind speed, and pressure
- Clean, responsive UI with no API key setup required

## Project Structure
```text
.
├── weather_app.py          # Python + Streamlit version
├── requirements.txt        # Python dependencies
├── vercel-app/             # Static HTML/CSS/JS version deployed on Vercel
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── vercel.json
├── .gitignore
└── README.md
```

## Run the Streamlit App Locally
```bash
pip install -r requirements.txt
streamlit run weather_app.py
```

## Deploy the Static Version on Vercel
```bash
npx vercel deploy vercel-app --prod
```
