#This will pull gold prices
#imported requests to allow requests from public API Documents, used from datetime to only pull datetime as a tool and information

import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import sqlite3

#Variables used to pull information for Gold: Price, High, Low, and the current session

response = requests.get("https://biquote.io/api/XAUUSD")
hourly_response = requests.get("https://biquote.io/api/XAUUSD/ohlc?interval=1h&limit=168")
connection = sqlite3.connect("gold_prices.db")
cursor = connection.cursor()
cursor.execute("CREATE TABLE IF NOT EXISTS hourly_prices (open_time TEXT PRIMARY KEY, open_price REAL, high_price REAL, low_price REAL, close_price REAL)")
bar_data = hourly_response.json()
data = response.json()
price = data["mid"]
timestamp = data["timestamp"]
high = data["high"]
low = data["low"]
bars = bar_data["bars"]
session = ""
session_time = datetime.fromisoformat(timestamp)
time_zone = ZoneInfo("America/New_York")
session_high = 0
session_low = 5000

#Check which session we are currently under
session_time = session_time.astimezone(ZoneInfo("America/New_York"))
if session_time.weekday() == 4 and session_time.hour >=17 or session_time.weekday() == 5 or session_time.weekday() == 6 and session_time.hour <= 18:
    print(f"Market is currently closed. Price ended daily at {price}")
elif session_time.weekday() == 6 and session_time.hour >= 18:
    session = "Asia"
elif session_time.weekday() == 0 and session_time.hour >= 3 and session_time.hour <= 9: 
    session = "London"
elif session_time.weekday() == 0 and session_time.hour >= 9 and session_time.hour <= 12:
    session = "New York/London"
elif session_time.weekday() == 0 and session_time.hour >= 12 and session_time.hour <= 17:
    session = "New York"
elif session_time.weekday() == 0 and session_time.hour >= 18 or session_time.weekday() == 1 and session_time.hour <= 3:
    session = "Asia"
elif session_time.weekday() == 1 and session_time.hour >= 3 and session_time.hour <= 9:
    session = "London"
elif session_time.weekday() == 1 and session_time.hour >= 9 and session_time.hour <=12:
    session = "New York/London"
elif session_time.weekday() == 1 and session_time.hour >= 12 and session_time.hour <= 17:
    session = "New York"
elif session_time.weekday() == 1 and session_time.hour <= 18 or session_time.weekday() == 2 and session_time.hour <= 3:
    session = "Asia"
elif session_time.weekday() == 2 and session_time.hour >= 3 and session_time.hour <= 9:
    session = "London"
elif session_time.weekday() == 2 and session_time.hour >= 9 and session_time.hour <= 12:
    session = "New York/London"
elif session_time.weekday() == 2 and session_time.hour >= 12 and session_time.hour <= 17:
    session = "New York"
elif session_time.weekday() == 2 and session_time.hour >= 18 or session_time.weekday() == 3 and session_time.hour <= 3:
    session = "Asia"
elif session_time.weekday() == 3 and session_time.hour >= 3 and session_time.hour <= 9:
    session = "London"
elif session_time.weekday() == 3 and session_time.hour >= 9 and session_time.hour <= 12:
    session = "New York/London"
elif session_time.weekday() == 3 and session_time.hour >= 12 and session_time.hour <= 17:
    session = "New York"
elif session_time.weekday() == 3 and session_time.hour >= 18 or session_time.weekday() == 4 and session_time.hour <= 3:
    session = "Asia"
elif session_time.weekday() == 4 and session_time.hour >= 3 and session_time.hour <= 9:
    session = "London"
elif session_time.weekday() == 4 and session_time.hour >= 9 and session_time.hour <= 12:
    session = "New York/London"
elif session_time.weekday() == 4 and session_time.hour >= 12 and session_time.hour < 17:
    session = "New York"

#For loop to check bars for the hourly interval and check what session it currently is
if session == "Asia":
    session_start = session_time.replace(hour = 18, minute = 0, second = 0, microsecond = 0)
    if session_time.hour < 3:
        session_start = session_start - timedelta(days = 1)
    session_end = session_start + timedelta(hours = 9)
if session == "London":
    session_start = session_time.replace(hour = 3, minute = 0, second = 0, microsecond = 0)
    session_end = session_time.replace(hour = 9, minute = 0, second = 0, microsecond = 0)
if session == "New York":
    session_start = session_time.replace(hour = 12, minute = 0, second = 0, microsecond = 0)
    session_end = session_time.replace(hour = 17, minute = 0, second = 0, microsecond = 0)
if session == "New York/London":
    session_start = session_time.replace(hour = 9, minute = 0, second = 0, microsecond = 0)
    session_end = session_time.replace(hour = 12, minute = 0, second = 0, microsecond = 0)

for bar in bars:
    cursor.execute("INSERT OR REPLACE INTO hourly_prices VALUES (?, ?, ?, ?, ?)", (bar['openTime'], bar['open'], bar['high'], bar['low'], bar['close']))
    bar_time = datetime.fromisoformat(bar["openTime"])
    bar_time = bar_time.astimezone(ZoneInfo("America/New_York"))
    if session_start <= bar_time < session_end:
        if bar["high"] > session_high:
            session_high = bar["high"]
        if bar["low"] < session_low:
            session_low = bar["low"]
connection.commit()
connection.close()
print(f"It is currently {session} Session, the current price is {price} with a low of {session_low} and a high of {session_high}")