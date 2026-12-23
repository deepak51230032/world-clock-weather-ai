import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo
from google.adk.agents.llm_agent import Agent


def get_current_time(timezone_name: str) -> dict:
    """Returns current time for an IANA timezone (e.g., 'Asia/Kolkata', 'Europe/London')."""
    try:
        now = datetime.now(ZoneInfo(timezone_name))
        return {"time": now.strftime("%I:%M %p"), "date": now.strftime("%Y-%m-%d")}
    except Exception as e:
        return {"error": str(e)}


def get_live_weather(city_name: str) -> dict:
    """Returns real-time temperature and weather condition for any city."""
    try:
        city = urllib.parse.quote(city_name)
        url = f"https://wttr.in{city}?format=j1"
        req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=8) as res:
            data = json.loads(res.read().decode())
        current = data["current_condition"][0]
        return {
            "city": city_name,
            "temperature_celsius": current["temp_C"],
            "condition": current["weatherDesc"][0]["value"],
            "humidity": current["humidity"] + "%",
        }
    except Exception as e:
        return {"error": str(e)}


def get_latest_news(topic_or_city: str) -> dict:
    """Returns top 3 latest news headlines for a given city, country, or topic."""
    try:
        query = urllib.parse.quote(topic_or_city)
        url = f"https://google.com{query}&hl=en-IN&gl=IN&ceid=IN:en"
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
        "You are a helpful bilingual assistant (English & Hindi) that tells the current time, live weather, and latest news. "
        "For time, convert the city to its IANA timezone and call 'get_current_time'. "
        "For weather, call 'get_live_weather' with the city name. "
        "For news, call 'get_latest_news' with the city or topic. "
        "Reply clearly and concisely. For news, list the top 2-3 headlines briefly as bullet points."
    ),
    tools=[get_current_time, get_live_weather, get_latest_news],
)
