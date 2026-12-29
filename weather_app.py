import html
import requests
import streamlit as st

st.set_page_config(
    page_title="Weather Web App",
    page_icon="🌦️",
    layout="centered",
)

# Subtle modern card styling that adapts cleanly across themes
st.markdown(
    """
    <style>
    .weather-hero {
        background: linear-gradient(135deg, #1d4ed8 0%, #0ea5e9 55%, #38bdf8 100%);
        border-radius: 18px;
        padding: 1.75rem 2rem;
        color: #ffffff;
        margin: 1rem 0 1.25rem 0;
        box-shadow: 0 12px 30px rgba(14, 165, 233, 0.25);
    }
    .weather-hero p.weather-city {
        font-size: 1.65rem !important;
        font-weight: 700 !important;
        margin: 0 !important;
        line-height: 1.25 !important;
        color: #ffffff !important;
    }
    .weather-hero p.weather-cond {
        font-size: 1.05rem !important;
        opacity: 0.94;
        margin: 0.3rem 0 0.85rem 0 !important;
        color: #ffffff !important;
    }
    .weather-hero p.weather-temp {
        font-size: 3.25rem !important;
        font-weight: 800 !important;
        line-height: 1.05 !important;
        margin: 0 !important;
        color: #ffffff !important;
    }
    .weather-hero p.weather-sub {
        font-size: 0.95rem !important;
        opacity: 0.92;
        margin: 0.45rem 0 0 0 !important;
        color: #ffffff !important;
    }
    .source-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.35);
        border-radius: 999px;
        padding: 0.15rem 0.65rem;
        font-size: 0.78rem;
        margin-top: 0.85rem;
        color: #ffffff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

WMO_CODES = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌧️"),
    56: ("Light freezing drizzle", "🌧️"),
    57: ("Dense freezing drizzle", "🌧️"),
    61: ("Slight rain", "🌦️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    66: ("Light freezing rain", "🌨️"),
    67: ("Heavy freezing rain", "🌨️"),
    71: ("Slight snow fall", "🌨️"),
    73: ("Moderate snow fall", "❄️"),
    75: ("Heavy snow fall", "❄️"),
    77: ("Snow grains", "❄️"),
    80: ("Slight rain showers", "🌦️"),
    81: ("Moderate rain showers", "🌧️"),
    82: ("Violent rain showers", "⛈️"),
    85: ("Slight snow showers", "🌨️"),
    86: ("Heavy snow showers", "❄️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with slight hail", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️"),
}


def fetch_open_meteo(city: str, unit_system: str) -> dict:
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    geo_resp = requests.get(
        geo_url,
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=10,
    )
    geo_resp.raise_for_status()
    geo_data = geo_resp.json()
    results = geo_data.get("results") or []
    if not results:
        raise ValueError(f"City '{city}' not found. Please check the spelling and try again.")

    place = results[0]
    lat = place["latitude"]
    lon = place["longitude"]
    resolved_city = place.get("name", city)
    region_parts = [place.get("admin1"), place.get("country")]
    region = ", ".join(part for part in region_parts if part)

    is_metric = unit_system == "metric"
    temp_param = "celsius" if is_metric else "fahrenheit"
    wind_param = "kmh" if is_metric else "mph"
    temp_unit = "°C" if is_metric else "°F"

    forecast_url = "https://api.open-meteo.com/v1/forecast"
    forecast_resp = requests.get(
        forecast_url,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "weather_code,wind_speed_10m,surface_pressure"
            ),
            "temperature_unit": temp_param,
            "wind_speed_unit": wind_param,
        },
        timeout=10,
    )
    forecast_resp.raise_for_status()
    current = forecast_resp.json().get("current", {})

    code = int(current.get("weather_code", -1))
    description, emoji = WMO_CODES.get(code, ("Current weather", "🌍"))
    wind_val = float(current.get("wind_speed_10m", 0.0))
    wind_display = f"{wind_val:.1f} km/h" if is_metric else f"{wind_val:.1f} mph"
    pressure_val = current.get("surface_pressure")
    pressure_display = f"{pressure_val:.0f} hPa" if pressure_val is not None else "N/A"

    return {
        "city": resolved_city,
        "region": region,
        "temp": f"{float(current.get('temperature_2m', 0.0)):.1f}{temp_unit}",
        "feels_like": f"{float(current.get('apparent_temperature', 0.0)):.1f}{temp_unit}",
        "humidity": f"{current.get('relative_humidity_2m', 'N/A')}%",
        "condition": description,
        "emoji": emoji,
        "wind": wind_display,
        "pressure": pressure_display,
        "source": "Open-Meteo",
    }


def main() -> None:
    st.title("🌦️ Weather Web App")
    st.caption("Real-time weather for any city worldwide — built with Python & Streamlit.")

    with st.sidebar:
        st.header("⚙️ Settings")
        unit_choice = st.radio("Temperature Unit", ["Celsius (°C)", "Fahrenheit (°F)"], index=0)
        unit_system = "metric" if "Celsius" in unit_choice else "imperial"

        data_source = st.selectbox(
            "Weather Data Source",
            ["Auto", "Open-Meteo"],
            index=0,
        )

    with st.form("weather_form", clear_on_submit=False):
        city = st.text_input("City Name", value="London", placeholder="e.g., Mumbai, London, Tokyo, New York")
        submitted = st.form_submit_button("Get Weather", type="primary", use_container_width=True)

    if submitted or city.strip():
        city_clean = city.strip()
        if not city_clean:
            st.warning("Please enter a city name.")
            return

        with st.spinner(f"Fetching weather for {city_clean}..."):
            try:
                # Both Auto and Open-Meteo use Open-Meteo directly (no API key required)
                weather = fetch_open_meteo(city_clean, unit_system)
                badge_label = "Auto (Open-Meteo)" if data_source == "Auto" else "Open-Meteo"
            except requests.RequestException:
                st.error("Network error while contacting the weather service. Please check your connection and try again.")
                return
            except ValueError as err:
                st.warning(str(err))
                return
            except Exception as err:
                st.error(f"Could not fetch weather data: {err}")
                return

        location_label = f"{weather['city']}, {weather['region']}" if weather["region"] else weather["city"]
        st.markdown(
            f"""
            <div class="weather-hero">
                <p class="weather-city">{html.escape(location_label)}</p>
                <p class="weather-cond">{html.escape(weather['emoji'])} {html.escape(weather['condition'])}</p>
                <p class="weather-temp">{html.escape(weather['temp'])}</p>
                <p class="weather-sub">Feels like {html.escape(weather['feels_like'])}</p>
                <span class="source-badge">Source: {html.escape(badge_label)}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("🌡️ Temperature", weather["temp"])
        col2.metric("💧 Humidity", weather["humidity"])
        col3.metric("🌬️ Wind Speed", weather["wind"])
        col4.metric("🧭 Pressure", weather["pressure"])


if __name__ == "__main__":
    main()
