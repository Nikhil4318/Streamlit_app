const WMO_CODES = {
  0: ["Clear sky", "☀️"],
  1: ["Mainly clear", "🌤️"],
  2: ["Partly cloudy", "⛅"],
  3: ["Overcast", "☁️"],
  45: ["Fog", "🌫️"],
  48: ["Depositing rime fog", "🌫️"],
  51: ["Light drizzle", "🌦️"],
  53: ["Moderate drizzle", "🌦️"],
  55: ["Dense drizzle", "🌧️"],
  56: ["Light freezing drizzle", "🌧️"],
  57: ["Dense freezing drizzle", "🌧️"],
  61: ["Slight rain", "🌦️"],
  63: ["Moderate rain", "🌧️"],
  65: ["Heavy rain", "🌧️"],
  66: ["Light freezing rain", "🌨️"],
  67: ["Heavy freezing rain", "🌨️"],
  71: ["Slight snow fall", "🌨️"],
  73: ["Moderate snow fall", "❄️"],
  75: ["Heavy snow fall", "❄️"],
  77: ["Snow grains", "❄️"],
  80: ["Slight rain showers", "🌦️"],
  81: ["Moderate rain showers", "🌧️"],
  82: ["Violent rain showers", "⛈️"],
  85: ["Slight snow showers", "🌨️"],
  86: ["Heavy snow showers", "❄️"],
  95: ["Thunderstorm", "⛈️"],
  96: ["Thunderstorm with slight hail", "⛈️"],
  99: ["Thunderstorm with heavy hail", "⛈️"],
};

const weatherForm = document.getElementById("weatherForm");
const cityInput = document.getElementById("cityInput");
const submitBtn = document.getElementById("submitBtn");
const dataSourceSelect = document.getElementById("dataSource");
const statusMsg = document.getElementById("statusMsg");
const weatherResult = document.getElementById("weatherResult");

const heroCity = document.getElementById("heroCity");
const heroCond = document.getElementById("heroCond");
const heroTemp = document.getElementById("heroTemp");
const heroFeels = document.getElementById("heroFeels");
const heroSource = document.getElementById("heroSource");

const metricTemp = document.getElementById("metricTemp");
const metricHumidity = document.getElementById("metricHumidity");
const metricWind = document.getElementById("metricWind");
const metricPressure = document.getElementById("metricPressure");

const sidebar = document.getElementById("sidebar");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");
const settingsToggle = document.getElementById("settingsToggle");
const sidebarClose = document.getElementById("sidebarClose");

let lastCity = "London";

function getSelectedUnit() {
  const checked = document.querySelector('input[name="unit"]:checked');
  return checked ? checked.value : "metric";
}

function getSourceBadge() {
  return dataSourceSelect.value === "Auto" ? "Auto (Open-Meteo)" : "Open-Meteo";
}

function showStatus(text, type = "info") {
  statusMsg.textContent = text;
  statusMsg.className = `status-msg ${type}`;
  statusMsg.classList.remove("hidden");
}

function hideStatus() {
  statusMsg.classList.add("hidden");
}

function setSidebarOpen(open) {
  sidebar.classList.toggle("open", open);
  sidebarBackdrop.classList.toggle("open", open);
}

async function fetchOpenMeteo(city, unitSystem) {
  const geoUrl = new URL("https://geocoding-api.open-meteo.com/v1/search");
  geoUrl.searchParams.set("name", city);
  geoUrl.searchParams.set("count", "1");
  geoUrl.searchParams.set("language", "en");
  geoUrl.searchParams.set("format", "json");

  const geoResp = await fetch(geoUrl.toString());
  if (!geoResp.ok) {
    throw new Error(`Geocoding service returned HTTP ${geoResp.status}.`);
  }
  const geoData = await geoResp.json();
  const results = geoData.results || [];
  if (results.length === 0) {
    const notFound = new Error(`City '${city}' not found. Please check the spelling and try again.`);
    notFound.isUserWarning = true;
    throw notFound;
  }

  const place = results[0];
  const isMetric = unitSystem === "metric";
  const tempUnit = isMetric ? "°C" : "°F";

  const forecastUrl = new URL("https://api.open-meteo.com/v1/forecast");
  forecastUrl.searchParams.set("latitude", String(place.latitude));
  forecastUrl.searchParams.set("longitude", String(place.longitude));
  forecastUrl.searchParams.set(
    "current",
    "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,surface_pressure"
  );
  forecastUrl.searchParams.set("temperature_unit", isMetric ? "celsius" : "fahrenheit");
  forecastUrl.searchParams.set("wind_speed_unit", isMetric ? "kmh" : "mph");

  const forecastResp = await fetch(forecastUrl.toString());
  if (!forecastResp.ok) {
    throw new Error(`Weather service returned HTTP ${forecastResp.status}.`);
  }
  const forecastData = await forecastResp.json();
  const current = forecastData.current || {};

  const code = Number(current.weather_code ?? -1);
  const [description, emoji] = WMO_CODES[code] || ["Current weather", "🌍"];
  const region = [place.admin1, place.country].filter(Boolean).join(", ");
  const locationLabel = region ? `${place.name}, ${region}` : place.name;

  const tempVal = Number(current.temperature_2m ?? 0).toFixed(1) + tempUnit;
  const feelsVal = Number(current.apparent_temperature ?? 0).toFixed(1) + tempUnit;
  const humidityVal = current.relative_humidity_2m != null ? `${current.relative_humidity_2m}%` : "N/A";
  const windVal = `${Number(current.wind_speed_10m ?? 0).toFixed(1)} ${isMetric ? "km/h" : "mph"}`;
  const pressureVal = current.surface_pressure != null ? `${Math.round(current.surface_pressure)} hPa` : "N/A";

  return {
    locationLabel,
    conditionLabel: `${emoji} ${description}`,
    tempVal,
    feelsVal,
    humidityVal,
    windVal,
    pressureVal,
  };
}

async function loadWeather(city) {
  const cityClean = city.trim();
  if (!cityClean) {
    weatherResult.classList.add("hidden");
    showStatus("Please enter a city name.", "warning");
    return;
  }

  lastCity = cityClean;
  submitBtn.disabled = true;
  showStatus(`Fetching weather for ${cityClean}...`, "info");

  try {
    const data = await fetchOpenMeteo(cityClean, getSelectedUnit());

    heroCity.textContent = data.locationLabel;
    heroCond.textContent = data.conditionLabel;
    heroTemp.textContent = data.tempVal;
    heroFeels.textContent = `Feels like ${data.feelsVal}`;
    heroSource.textContent = `Source: ${getSourceBadge()}`;

    metricTemp.textContent = data.tempVal;
    metricHumidity.textContent = data.humidityVal;
    metricWind.textContent = data.windVal;
    metricPressure.textContent = data.pressureVal;

    hideStatus();
    weatherResult.classList.remove("hidden");
  } catch (err) {
    weatherResult.classList.add("hidden");
    if (err.isUserWarning) {
      showStatus(err.message, "warning");
    } else {
      showStatus(`Could not fetch weather data: ${err.message}`, "error");
    }
  } finally {
    submitBtn.disabled = false;
  }
}

weatherForm.addEventListener("submit", (event) => {
  event.preventDefault();
  loadWeather(cityInput.value);
});

document.querySelectorAll('input[name="unit"]').forEach((radio) => {
  radio.addEventListener("change", () => {
    if (lastCity) {
      loadWeather(lastCity);
    }
  });
});

dataSourceSelect.addEventListener("change", () => {
  if (!weatherResult.classList.contains("hidden")) {
    heroSource.textContent = `Source: ${getSourceBadge()}`;
  }
});

settingsToggle.addEventListener("click", () => setSidebarOpen(true));
sidebarClose.addEventListener("click", () => setSidebarOpen(false));
sidebarBackdrop.addEventListener("click", () => setSidebarOpen(false));

// Initial load
loadWeather(cityInput.value);
