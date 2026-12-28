# 🌦️ Israel Weather MCP

MCP Server לתחזית מזג אוויר בישראל — **בלי API**, עם דפדפן אמיתי.

הפרויקט חושף ל-LLM כלים (Tools) שמפעילים דפדפן Chromium דרך **Playwright**, מנווטים לאתר
[weather2day.co.il](https://www.weather2day.co.il/forecast), מחפשים עיר, בוחרים אותה,
ומחלצים את תוכן דף התחזית כך שהמודל יוכל לענות על שאלות מזג אוויר בישראל ישירות בשיחה.

## 🎯 מטרת הפרויקט

- מימוש עצמאי של MCP Server (באמצעות `FastMCP`).
- הוספת יכולות שליטה בדפדפן ל-LLM באמצעות Playwright.
- הדגמת זרימת Agent: המודל מחליט בעצמו איזה כלי להפעיל ובאיזה סדר.

## 🛠️ סטאק טכנולוגי

| רכיב | תפקיד |
|---|---|
| **MCP SDK** (`mcp`) | פרוטוקול וחשיפת Tools ל-LLM |
| **Playwright** | אוטומציה של דפדפן Chromium |
| **Anthropic API** | המודל שמנהל את השיחה ובוחר בכלים |
| **uv** | ניהול סביבה ותלויות |

## 📁 מבנה הפרויקט

```
IsraelWeather_MCP/
├── host.py            # צ'אט טרמינל שמחבר את ה-LLM לכל ה-MCP servers
├── client.py          # MCP Client גנרי (מריץ שרת כתת-תהליך)
├── weather_Israel.py  # ⭐ MCP Server לתחזית בישראל (Playwright)
├── weather_USA.py     # MCP Server לדוגמה לארה"ב (API)
├── test_israel.py     # סקריפט בדיקה לכלים של ישראל
├── pyproject.toml     # תלויות
└── .env.example       # דוגמת משתני סביבה
```

## 🚀 התקנה והרצה

### 1. התקנת תלויות

```bash
uv sync
```

### 2. התקנת דפדפן Chromium עבור Playwright

```bash
uv run playwright install chromium
```

### 3. הגדרת מפתח API

העתיקי את `.env.example` ל-`.env` והזיני את המפתח:

```
ANTHROPIC_API_KEY=your_anthropic_api_key
```

### 4. הרצת הצ'אט

```bash
uv run host.py
```

הקלידי שאלה על מזג האוויר בעיר בישראל. ה-Host יזהה את ה-MCP הנכון, יפעיל את הכלים
בזו אחר זו, ודפדפן Chromium ייפתח עם דף התחזית של העיר.

### בדיקה מהירה (אופציונלי)

```bash
uv run test_israel.py
```

הסקריפט מריץ את כל 4 הכלים ברצף עבור ירושלים ומדפיס את התוצאה.

## 🧰 הכלים (Tools) של `weather_Israel.py`

| כלי | מה הוא עושה |
|---|---|
| `open_weather_forecast_israel` | פותח דפדפן ומנווט לדף התחזית של האתר |
| `enter_weather_forecast_city_israel(city)` | מזין שם עיר בשדה החיפוש וממתין להצעות |
| `select_weather_forecast_city_israel` | בוחר את ההצעה הראשונה וממתין לטעינת דף התחזית |
| `extract_weather_forecast_israel` | מחלץ ומנקה את תוכן הדף (מזג אוויר נוכחי, שבועי ושעתי) ומחזיר ל-LLM |

## 💬 דוגמאות לשאלות

- "מה מזג האוויר בירושלים עכשיו?"
- "מה התחזית לחיפה לשבוע הקרוב?"
- "האם יהיה גשם בתל אביב היום?"
- "מה הטמפרטורה הצפויה בבאר שבע בשעות הבוקר?"
- "תן לי תחזית שעתית לאילת"

## 🔒 הערות

- הדפדפן נפתח **עם חלון גלוי** (`headless=False`) כדי שתוכלי לראות את הפעולה.
- ה-MCP פועל עם `stdio` transport — ה-Host מריץ אותו כתת-תהליך.
- אם האתר משתנה (מבנה DOM), ייתכן שיהיה צורך לעדכן את ה-selectors בראש `weather_Israel.py`.
