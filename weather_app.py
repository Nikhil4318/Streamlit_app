import requests
import streamlit as st

st.set_page_config(page_title="Weather Web App", page_icon="🌦️", layout="centered")

WEATHER_CODES = {
    0: "☀️ Clear sky",
    1: "🌤️ Mainly clear",
    2: "⛅ Partly cloudy",
    3: "☁️ Overcast",
    45: "🌫️ Fog",
    51: "🌦️ Light drizzle",
    53: "🌦️ Moderate drizzle",
    61: "🌦️ Slight rain",
    63: "🌧️ Moderate rain",
    65: "🌧️ Heavy rain",
    71: "🌨️ Light snow",
    73: "❄️ Moderate snow",
    75: "❄️ Heavy snow",
    80: "🌦️ Rain showers",
    95: "⛈️ Thunderstorm",
}


def get_weather(city, is_celsius):
    geo_res = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=10,
    )
    geo_res.raise_for_status()
    geo = geo_res.json()

    if not geo.get("results"):
        return None

    place = geo["results"][0]
    weather_res = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,surface_pressure",
            "temperature_unit": "celsius" if is_celsius else "fahrenheit",
            "wind_speed_unit": "kmh" if is_celsius else "mph",
        },
        timeout=10,
    )
    weather_res.raise_for_status()
    weather = weather_res.json()["current"]

    return {
        "name": f"{place['name']}, {place.get('country', '')}".strip(", "),
        "condition": WEATHER_CODES.get(weather["weather_code"], "🌍 Weather update"),
        "temp": weather["temperature_2m"],
        "feels_like": weather["apparent_temperature"],
        "humidity": weather["relative_humidity_2m"],
        "wind": weather["wind_speed_10m"],
        "pressure": weather["surface_pressure"],
    }


st.title("🌦️ Weather Web App")
st.write("Check real-time weather for any city worldwide.")

with st.sidebar:
    st.header("Settings")
    unit = st.radio("Temperature Unit", ["Celsius (°C)", "Fahrenheit (°F)"])
    source = st.selectbox("Weather Data Source", ["Auto", "Open-Meteo"])

is_celsius = unit == "Celsius (°C)"
temp_unit = "°C" if is_celsius else "°F"
wind_unit = "km/h" if is_celsius else "mph"

city = st.text_input("City Name", "London")

if st.button("Get Weather", type="primary") or city.strip():
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        try:
            data = get_weather(city.strip(), is_celsius)
        except requests.RequestException:
            st.error("Could not reach the weather service. Please try again.")
            data = "error"

        if data is None:
            st.warning(f"City '{city}' not found.")
        elif data != "error":
            st.subheader(f"{data['name']} — {data['condition']}")
            st.caption(f"Source: {source} (Open-Meteo)")

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Temperature", f"{data['temp']:.1f}{temp_unit}", f"Feels like {data['feels_like']:.1f}{temp_unit}")
            col2.metric("Humidity", f"{data['humidity']}%")
            col3.metric("Wind Speed", f"{data['wind']:.1f} {wind_unit}")
            col4.metric("Pressure", f"{data['pressure']:.0f} hPa")
