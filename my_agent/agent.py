import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo
from google.adk.agents.llm_agent import Agent

WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Depositing rime fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    80: "Slight rain showers", 81: "Moderate rain showers", 82: "Violent rain showers",
    95: "Thunderstorm",
}

def get_current_time(timezone_name: str) -> dict:
    """Returns current time for an IANA timezone (e.g., 'Asia/Kolkata', 'Europe/London')."""
    try:
        now = datetime.now(ZoneInfo(timezone_name))
        return {"time": now.strftime("%I:%M %p"), "date": now.strftime("%Y-%m-%d")}
    except Exception as e:
        return {"error": str(e)}

def get_live_weather(city_name: str) -> dict:
    """Returns real-time temperature and weather condition for any city using Open-Meteo."""
    try:
        city = urllib.parse.quote(city_name)
        geo_url = urllib.parse.urlunparse((
            "https", "https://open-meteo.com", "/v1/search",
            "", f"name={city}&count=1&language=en&format=json", ""
        ))
        req1 = urllib.request.Request(geo_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req1, timeout=8) as res:
            geo_data = json.loads(res.read().decode())

        if not geo_data.get("results"):
            return {"error": f"City '{city_name}' not found."}

        place = geo_data["results"][0]
        lat, lon = place["latitude"], place["longitude"]

        weather_url = urllib.parse.urlunparse((
            "https", "https://open-meteo.com", "/v1/forecast",
            "", f"latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,weather_code", ""
        ))
        req2 = urllib.request.Request(weather_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req2, timeout=8) as res:
            w_data = json.loads(res.read().decode())

        current = w_data["current"]
        code = current.get("weather_code", 0)
        return {
            "city": place.get("name", city_name),
            "temperature_celsius": current["temperature_2m"],
            "condition": WEATHER_CODES.get(code, "Clear"),
            "humidity": f"{current['relative_humidity_2m']}%",
        }
    except Exception as e:
        return {"error": str(e)}

def get_latest_news(topic_or_city: str) -> dict:
    """Returns top 3 latest news headlines for a given city, country, or topic."""
    try:
        query = urllib.parse.quote(topic_or_city)
        url = urllib.parse.urlunparse((
            "https", "https://google.com", "/rss/search",
            "", f"q={query}&hl=en-IN&gl=IN&ceid=IN:en", ""
        ))
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as res:
            xml_data = res.read()
        root = ET.fromstring(xml_data)
        headlines = []
        for item in root.findall("./channel/item")[:3]:
            title = item.find("title")
            if title is not None and title.text:
                headlines.append(title.text)
        return {"topic": topic_or_city, "top_headlines": headlines}
    except Exception as e:
        return {"error": str(e)}

root_agent = Agent(
    model="gemini-3.5-flash-lite",
    name="root_agent",
    description="Tells current time, live weather, and latest news updates in any city or topic.",
    instruction=(
        "You are a helpful bilingual assistant (English & Hindi) for current time, live weather, and latest news. "
        "For time, convert the city to its IANA timezone and call 'get_current_time'. "
        "For weather, call 'get_live_weather' with the city name. "
        "For news, call 'get_latest_news' with the city or topic. "
        "When asked for time, weather, and news together, reply in this clean format:\n"
        "Time & Weather: <1 short sentence with exact time and temperature in °C>.\n\n"
        "Top News:\n• <Headline 1>\n• <Headline 2>\n"
        "Do NOT use markdown symbols like ** or #."
    ),
    tools=[get_current_time, get_live_weather, get_latest_news],
)
