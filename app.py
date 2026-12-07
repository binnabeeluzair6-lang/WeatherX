
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import date, timedelta

st.set_page_config(
    page_title="WeatherX | Weather Intelligence",
    page_icon="🌦️",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #07111f, #101c35, #10152b);
    color: #f1f5f9;
}

header[data-testid="stHeader"] {
    background: transparent;
}

h1, h2, h3, p, label, span {
    color: #f1f5f9;
}

h1 {
    font-size: 42px !important;
    font-weight: 800 !important;
}

h2 {
    color: #67e8f9 !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #172b49, #17213b);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #25617c;
    box-shadow: 0 5px 18px #0005;
}

[data-testid="stMetricLabel"] {
    color: #a5c9df !important;
}

[data-testid="stMetricValue"] {
    color: #67e8f9 !important;
    font-weight: 800;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg, #0891b2, #2563eb) !important;
    color: white !important;
    border: 1px solid #67e8f9 !important;
    border-radius: 10px !important;
    min-height: 45px;
    font-weight: 700 !important;
    transition: 0.2s;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(90deg, #0e7490, #1d4ed8) !important;
    border: 1px solid white !important;
    transform: translateY(-2px);
}

.stButton > button p,
.stDownloadButton > button p {
    color: white !important;
}

[data-testid="stSidebar"] {
    background: #0b1629;
    border-right: 1px solid #1e4964;
}

[data-testid="stTextInput"] input,
[data-testid="stDateInput"] input {
    background: #172b49;
    color: white !important;
    border: 1px solid #25617c;
    border-radius: 9px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #25617c;
    border-radius: 12px;
}

hr {
    border-color: #24445f;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.title("🌦️ WeatherX")
st.markdown("### PROFESSIONAL WEATHER INTELLIGENCE")
st.caption("LIVE WEATHER  •  FORECASTING  •  HISTORICAL ANALYTICS")

# ---------------- API FUNCTIONS ----------------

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


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.title("🌦️ WeatherX")
    st.caption("WEATHER CONTROL CENTER")
    st.divider()

    city_name = st.text_input("📍 Search City", "Faisalabad")
    search = st.button("🔍 GET WEATHER", use_container_width=True)

    st.divider()
    st.markdown("**🌐 Data Provider**")
    st.info("Weather information powered by Open-Meteo.")
    st.caption("WeatherX Dashboard | Version 2.0")


if "city" not in st.session_state:
    st.session_state.city = "Faisalabad"

if search:
    if city_name.strip():
        st.session_state.city = city_name.strip()
    else:
        st.warning("Please enter a city name.")


# ---------------- WEATHER DASHBOARD ----------------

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

    st.markdown(
        f"### 📍 {city['name']}, {city.get('country', '')}"
    )
    st.caption(f"Last weather observation: {current['time']}")

    st.divider()

    # CURRENT WEATHER

    st.header("🌤️ Current Weather")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("🌡️ Temperature", f"{current['temperature_2m']} °C")
    c2.metric("🤔 Feels Like", f"{current['apparent_temperature']} °C")
    c3.metric("💧 Humidity", f"{current['relative_humidity_2m']} %")
    c4.metric("💨 Wind Speed", f"{current['wind_speed_10m']} km/h")

    st.divider()

    # HOURLY FORECAST

    st.header("📊 Hourly Forecast")

    hourly_df = pd.DataFrame({
        "Time": hourly["time"][:24],
        "Temperature": hourly["temperature_2m"][:24],
        "Rain Probability": hourly["precipitation_probability"][:24]
    })

    # Temperature Graph

    fig = px.line(
        hourly_df,
        x="Time",
        y="Temperature",
        title="Next 24 Hours Temperature",
        markers=True,
        text="Temperature"
    )

    fig.update_traces(
        line=dict(color="#22d3ee", width=4),
        marker=dict(size=9, color="#ffffff", line=dict(width=2, color="#0891b2")),
        texttemplate="%{text}°",
        textposition="top center",
        textfont=dict(color="white", size=11),
        hovertemplate="<b>Time:</b> %{x}<br><b>Temperature:</b> %{y} °C<extra></extra>"
    )

    fig.update_layout(
        template="plotly_dark",
        height=500,
        paper_bgcolor="#101c35",
        plot_bgcolor="#101c35",
        font=dict(color="white", size=13),
        margin=dict(l=60, r=30, t=80, b=80),
        xaxis=dict(
            title="Time",
            showgrid=True,
            gridcolor="#526078",
            showline=True,
            linecolor="white",
            tickfont=dict(color="white", size=11),
            tickangle=-45,
            dtick=3 * 60 * 60 * 1000,
            tickformat="%H:%M"
        ),
        yaxis=dict(
            title="Temperature (°C)",
            showgrid=True,
            gridcolor="#526078",
            showline=True,
            linecolor="white",
            tickfont=dict(color="white", size=12),
            ticksuffix=" °C",
            zeroline=False
        ),
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    # Rain Probability Graph

    fig2 = px.bar(
        hourly_df,
        x="Time",
        y="Rain Probability",
        title="Next 24 Hours Rain Probability",
        text="Rain Probability"
    )

    fig2.update_traces(
        marker_color="#38bdf8",
        texttemplate="%{text}%",
        textposition="outside",
        textfont=dict(color="white", size=11),
        hovertemplate="<b>Time:</b> %{x}<br><b>Rain Probability:</b> %{y}%<extra></extra>"
    )

    fig2.update_layout(
        template="plotly_dark",
        height=450,
        paper_bgcolor="#101c35",
        plot_bgcolor="#101c35",
        font=dict(color="white", size=13),
        margin=dict(l=60, r=30, t=80, b=80),
        xaxis=dict(
            title="Time",
            showgrid=True,
            gridcolor="#526078",
            showline=True,
            linecolor="white",
            tickfont=dict(color="white", size=11),
            tickangle=-45,
            dtick=3 * 60 * 60 * 1000,
            tickformat="%H:%M"
        ),
        yaxis=dict(
            title="Rain Probability (%)",
            showgrid=True,
            gridcolor="#526078",
            showline=True,
            linecolor="white",
            tickfont=dict(color="white", size=12),
            ticksuffix="%",
            range=[0, 110],
            dtick=10
        ),
        showlegend=False
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # 7 DAY FORECAST

    st.header("📅 7-Day Forecast")

    forecast_df = pd.DataFrame({
        "Date": daily["time"],
        "Max Temperature": daily["temperature_2m_max"],
        "Min Temperature": daily["temperature_2m_min"],
        "Rain Probability": daily["precipitation_probability_max"]
    })

    st.dataframe(forecast_df, use_container_width=True)

    st.download_button(
        "⬇️ DOWNLOAD 7-DAY WEATHER REPORT",
        forecast_df.to_csv(index=False),
        file_name="WeatherX_Report.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.divider()

    # WEATHER ALERTS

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

    # TEMPERATURE ANALYTICS

    st.header("📈 Temperature Analytics")

    weekly_fig = px.bar(
        forecast_df,
        x="Date",
        y=["Max Temperature", "Min Temperature"],
        barmode="group",
        title="Weekly Temperature Comparison"
    )
    weekly_fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(weekly_fig, use_container_width=True)

    st.divider()

    # HISTORICAL ANALYTICS

    st.header("🕰️ Historical Weather Analytics")
    st.caption("Explore previous weather patterns and rainfall data.")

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

    if st.button("📊 ANALYZE HISTORICAL WEATHER", use_container_width=True):
        if start_date > end_date:
            st.error("Start date must be before end date.")
        else:
            with st.spinner("Loading historical weather data..."):
                history = get_history(lat, lon, start_date, end_date)

            hist = history["daily"]

            history_df = pd.DataFrame({
                "Date": hist["time"],
                "Maximum Temperature": hist["temperature_2m_max"],
                "Minimum Temperature": hist["temperature_2m_min"],
                "Rainfall": hist["precipitation_sum"]
            })

            st.success("Historical data loaded successfully!")

            a, b, c = st.columns(3)

            a.metric("Average Maximum", f"{history_df['Maximum Temperature'].mean():.1f} °C")
            b.metric("Average Minimum", f"{history_df['Minimum Temperature'].mean():.1f} °C")
            c.metric("Total Rainfall", f"{history_df['Rainfall'].sum():.1f} mm")

            history_fig = px.line(
                history_df,
                x="Date",
                y=["Maximum Temperature", "Minimum Temperature"],
                markers=True,
                title="Historical Temperature Trends"
            )
            history_fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(history_fig, use_container_width=True)

            rain_fig = px.bar(
                history_df,
                x="Date",
                y="Rainfall",
                title="Historical Daily Rainfall"
            )

            rain_fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(rain_fig, use_container_width=True)

            st.dataframe(history_df, use_container_width=True)

            st.download_button(
                "⬇️ DOWNLOAD HISTORICAL REPORT",
                history_df.to_csv(index=False),
                file_name="WeatherX_History.csv",
                mime="text/csv",
                use_container_width=True
            )

except requests.exceptions.RequestException:
    st.error("Internet connection or weather service error. Please try again.")

except Exception as e:
    st.error(f"Something went wrong: {e}")

st.divider()
st.caption("🌦️ WeatherX | Professional Weather Forecasting Dashboard")
