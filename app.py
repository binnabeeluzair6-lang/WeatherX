
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import date, timedelta

st.set_page_config(
    page_title="WeatherX",
    page_icon="🌦️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080812, #171333, #101b35);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
div[data-testid="stMetric"] {
    background: #252344;
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #514a83;
}
div[data-testid="stMetricValue"] {
    color: #8ee8ff;
}
</style>
""", unsafe_allow_html=True)

st.title("🌦️ WeatherX")
st.subheader("Professional Weather Forecasting & Analytics")
st.caption("Live weather • Forecast • Historical analytics")

@st.cache_data(ttl=600)
def get_city(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    response = requests.get(
        url,
        params={"name": city, "count": 1, "language": "en"},
        timeout=15
    )
    response.raise_for_status()
    data = response.json()

    if "results" not in data:
        return None

    return data["results"][0]


@st.cache_data(ttl=600)
def get_weather(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,precipitation_probability",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "forecast_days": 7,
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=3600)
def get_history(lat, lon, start, end):
    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": str(start),
        "end_date": str(end),
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "auto"
    }

    response = requests.get(url, params=params, timeout=25)
    response.raise_for_status()
    return response.json()


with st.sidebar:
    st.title("⚙️ WeatherX Settings")
    city_name = st.text_input("Search City", "Faisalabad")
    search = st.button("🔍 Get Weather", use_container_width=True)

    st.divider()
    st.info("Weather data powered by Open-Meteo")

if "city" not in st.session_state:
    st.session_state.city = "Faisalabad"

if search:
    st.session_state.city = city_name

try:
    city = get_city(st.session_state.city)

    if not city:
        st.error("City not found. Please try another city.")
        st.stop()

    lat = city["latitude"]
    lon = city["longitude"]
    weather = get_weather(lat, lon)

    current = weather["current"]
    daily = weather["daily"]
    hourly = weather["hourly"]

    st.caption(
        f"📍 {city['name']}, {city.get('country', '')}"
    )

    st.divider()
    st.header("🌤️ Current Weather")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Temperature", f"{current['temperature_2m']} °C")
    c2.metric("Feels Like", f"{current['apparent_temperature']} °C")
    c3.metric("Humidity", f"{current['relative_humidity_2m']} %")
    c4.metric("Wind Speed", f"{current['wind_speed_10m']} km/h")

    st.divider()
    st.header("📊 Hourly Forecast")

    hourly_df = pd.DataFrame({
        "Time": hourly["time"][:24],
        "Temperature": hourly["temperature_2m"][:24],
        "Rain Probability": hourly["precipitation_probability"][:24]
    })

    fig = px.line(
        hourly_df,
        x="Time",
        y="Temperature",
        title="Next 24 Hours Temperature",
        markers=True
    )
    fig.update_layout(template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.bar(
        hourly_df,
        x="Time",
        y="Rain Probability",
        title="Rain Probability"
    )
    fig2.update_layout(template="plotly_dark")
    st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.header("📅 7-Day Forecast")

    forecast_df = pd.DataFrame({
        "Date": daily["time"],
        "Max Temperature": daily["temperature_2m_max"],
        "Min Temperature": daily["temperature_2m_min"],
        "Rain Probability": daily["precipitation_probability_max"]
    })

    st.dataframe(forecast_df, use_container_width=True)

    st.download_button(
        "⬇️ Download 7-Day Weather Report",
        forecast_df.to_csv(index=False),
        file_name="WeatherX_Report.csv",
        mime="text/csv"
    )

    st.divider()
    st.header("⚠️ Smart Weather Alerts")

    alerts = []

    if max(daily["precipitation_probability_max"]) >= 60:
        alerts.append("🌧️ High rain probability in the forecast.")

    if current["weather_code"] in [95, 96, 99]:
        alerts.append("⛈️ Thunderstorm conditions reported.")

    if current["wind_speed_10m"] >= 40:
        alerts.append("💨 Strong winds reported.")

    if max(daily["temperature_2m_max"]) >= 40:
        alerts.append("🔥 Very high temperatures expected.")

    if min(daily["temperature_2m_min"]) <= 0:
        alerts.append("❄️ Very low temperatures expected.")

    if alerts:
        for alert in alerts:
            st.warning(alert)
    else:
        st.success("No alerts triggered by WeatherX thresholds.")

    st.divider()
    st.header("📈 Temperature Analytics")

    weekly_fig = px.bar(
        forecast_df,
        x="Date",
        y=["Max Temperature", "Min Temperature"],
        barmode="group",
        title="Weekly Temperature Comparison"
    )
    weekly_fig.update_layout(template="plotly_dark")
    st.plotly_chart(weekly_fig, use_container_width=True)

    st.divider()
    st.header("🕰️ Historical Weather Analytics")

    col1, col2 = st.columns(2)

    start_date = col1.date_input(
        "Start Date",
        date.today() - timedelta(days=14),
        max_value=date.today() - timedelta(days=6)
    )

    end_date = col2.date_input(
        "End Date",
        date.today() - timedelta(days=1),
        max_value=date.today() - timedelta(days=1)
    )

    if st.button("📊 Analyze Historical Weather"):
        if start_date > end_date:
            st.error("Start date must be before end date.")
        else:
            with st.spinner("Loading historical weather data..."):
                history = get_history(
                    lat, lon, start_date, end_date
                )

            hist = history["daily"]

            history_df = pd.DataFrame({
                "Date": hist["time"],
                "Maximum Temperature": hist["temperature_2m_max"],
                "Minimum Temperature": hist["temperature_2m_min"],
                "Rainfall": hist["precipitation_sum"]
            })

            st.success("Historical data loaded successfully!")

            a, b, c = st.columns(3)

            a.metric(
                "Average Maximum",
                f"{history_df['Maximum Temperature'].mean():.1f} °C"
            )

            b.metric(
                "Average Minimum",
                f"{history_df['Minimum Temperature'].mean():.1f} °C"
            )

            c.metric(
                "Total Rainfall",
                f"{history_df['Rainfall'].sum():.1f} mm"
            )

            history_fig = px.line(
                history_df,
                x="Date",
                y=["Maximum Temperature", "Minimum Temperature"],
                markers=True,
                title="Historical Temperature Trends"
            )

            history_fig.update_layout(template="plotly_dark")
            st.plotly_chart(history_fig, use_container_width=True)

            rain_fig = px.bar(
                history_df,
                x="Date",
                y="Rainfall",
                title="Historical Daily Rainfall"
            )

            rain_fig.update_layout(template="plotly_dark")
            st.plotly_chart(rain_fig, use_container_width=True)

            st.dataframe(history_df, use_container_width=True)

            st.download_button(
                "⬇️ Download Historical Report",
                history_df.to_csv(index=False),
                file_name="WeatherX_History.csv",
                mime="text/csv"
            )

except requests.exceptions.RequestException:
    st.error("Internet connection or weather service error. Please try again.")

except Exception as e:
    st.error(f"Something went wrong: {e}")

st.divider()
st.caption("WeatherX | Professional Weather Forecasting Dashboard")
