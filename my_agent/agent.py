import json
import urllib.request
import urllib.parse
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
        url = "".join(["https://", "wttr.in/", city, "?format=j1"])
        req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=8) as res:
            data = json.loads(res.read().decode())

        current = data["current_condition"][0]
        return {
            "city": city_name,
            "temperature_celsius": current["temp_C"],
            "condition": current["weatherDesc"][0]["value"],
            "humidity": current["humidity"] + "%"
        }
    except Exception as e:
        return {"error": str(e)}

root_agent = Agent(
    model='gemini-3.5-flash-lite',
    name='root_agent',
    description="Tells current time and live weather in any city.",
    instruction=(
        "You are a helpful assistant that tells the current time and live weather in cities. "
        "For time, convert the city to its IANA timezone and call 'get_current_time'. "
        "For weather, call 'get_live_weather' with the city name. "
        "Reply clearly in 1-2 short sentences."
    ),
    tools=[get_current_time, get_live_weather],
)
