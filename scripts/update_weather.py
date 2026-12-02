import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

params = urllib.parse.urlencode({
    "latitude": 16.0544,
    "longitude": 108.2022,
    "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m,precipitation",
    "timezone": "Asia/Ho_Chi_Minh",
})
URL = "https://api.open-meteo.com/v1/forecast?" + params

def fetch_weather():
    for attempt in range(3):
        try:
            with urllib.request.urlopen(URL, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))["current"]
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3)

def weather_meta(code, is_day, precip):
    # Bỏ qua báo mưa phùn ảo khi lượng mưa thực tế < 0.4 mm
    if code in (51, 53, 55, 56, 57, 61, 80) and precip < 0.4:
        code = 2

    if code == 0:
        return ("Nắng đẹp ven biển" if is_day else "Đêm biển quang đãng"), ("☀️" if is_day else "🌙"), "Biển lặng và ánh sáng trong vắt — giờ đẹp để sáng tạo."
    if code in (1, 2, 3):
        return ("Có mây dịu nhẹ" if is_day else "Đêm nhiều mây êm"), ("⛅" if is_day else "☁️"), "Gió biển mát rượi, không khí vừa vặn cho một ly cà phê."
    if code in (45, 48):
        return "Sương mù ven biển", "🌫️", "Lớp sương mỏng bảng lảng — đúng mood hoài niệm."
    if code in (51, 53, 55, 56, 57):
        return "Mưa phùn lất phất", "🌦️", "Tiếng mưa nhẹ ngoài khung cửa, hợp để chill và viết code."
    if code in (61, 63, 65, 66, 67, 80, 81, 82):
        return "Mưa rào Đà Nẵng", "🌧️", ("Trời đổ mưa rào — pha ly nước ấm và giữ nhịp thật êm." if is_day else "Biển đêm có mưa — bật đèn vàng và giữ nhịp thật êm.")
    if code in (95, 96, 99):
        return "Có dông ngoài khơi", "⛈️", "Ngoài trời nổi gió lớn, ở trong bể sứa ấm áp thôi."
    return "Thời tiết ôn hòa", "🌊", "Nhịp biển Đà Nẵng hôm nay thật dễ chịu."

cur = fetch_weather()

temp = round(cur["temperature_2m"])
feels = round(cur["apparent_temperature"])
hum = round(cur["relative_humidity_2m"])
wind = round(cur["wind_speed_10m"], 1)
precip = float(cur.get("precipitation", 0) or 0)
is_day = cur["is_day"] == 1
desc, icon, mood = weather_meta(cur["weather_code"], is_day, precip)

vn_now = datetime.now(timezone(timedelta(hours=7)))
updated = vn_now.strftime("%H:%M · %d/%m/%Y")
accent = "#64dfdf" if not is_day else "#72efdd"
accent2 = "#c77dff" if not is_day else "#f3a6d8"

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 104" width="900" height="104">
  <defs>
    <linearGradient id="wbg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#091124"/>
      <stop offset="50%" stop-color="#11203d"/>
      <stop offset="100%" stop-color="#1a1836"/>
    </linearGradient>
    <linearGradient id="wborder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.6"/>
      <stop offset="50%" stop-color="{accent2}" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.6"/>
    </linearGradient>
    <filter id="wglow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="16"/>
    </filter>
    <clipPath id="wclip">
      <rect width="900" height="104" rx="16"/>
    </clipPath>
  </defs>
  <g clip-path="url(#wclip)">
    <rect width="900" height="104" fill="url(#wbg)"/>
    <ellipse cx="140" cy="52" rx="120" ry="50" fill="{accent}" opacity="0.12" filter="url(#wglow)">
      <animate attributeName="opacity" values="0.09;0.17;0.09" dur="7s" repeatCount="indefinite"/>
    </ellipse>
    <ellipse cx="760" cy="52" rx="140" ry="55" fill="{accent2}" opacity="0.12" filter="url(#wglow)">
      <animate attributeName="opacity" values="0.14;0.08;0.14" dur="8s" repeatCount="indefinite"/>
    </ellipse>

    <circle cx="34" cy="30" r="4" fill="#64dfdf">
      <animate attributeName="opacity" values="1;0.25;1" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <text x="48" y="34" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="11" font-weight="600" letter-spacing="1.8" fill="#64dfdf">LIVE OCEAN WEATHER · DA NANG, VIETNAM</text>
    <text x="30" y="64" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="21" font-weight="700" fill="#f8fafc">{icon} {desc}</text>
    <text x="30" y="86" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="12" font-style="italic" fill="#a8bbd6">{mood}</text>

    <text x="866" y="48" text-anchor="end" font-family="Georgia, serif" font-size="38" font-weight="600" fill="#ffffff">{temp}°C</text>
    <text x="866" y="70" text-anchor="end" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="11.5" fill="#c7d6ee">Cảm giác {feels}°C  ·  Độ ẩm {hum}%  ·  Gió {wind} km/h</text>
    <text x="866" y="88" text-anchor="end" font-family="monospace" font-size="10.5" fill="#7c93b5">Cập nhật tự động: {updated} (GMT+7)</text>

    <rect x="1" y="1" width="898" height="102" rx="15" fill="none" stroke="url(#wborder)" stroke-width="1.2"/>
  </g>
</svg>
'''

with open("weather-danang.svg", "w", encoding="utf-8") as f:
    f.write(svg)
