
import asyncio
import re

from mcp.server.fastmcp import FastMCP
from playwright.async_api import (
    TimeoutError as PlaywrightTimeout,
    Error as PlaywrightError,
    async_playwright,
)


mcp = FastMCP("weather-Israel")

FORECAST_URL = "https://www.weather2day.co.il/forecast"
SEARCH_INPUT = "#city_search_forecast"
SUGGESTION_ITEMS = "#city_search_forecastautocomplete-list > div"

playwright = None
browser = None
page = None
last_city = ""

browser_lock = asyncio.Lock()


def clean_lines(text):
    lines = []

    for line in text.splitlines():
        line = re.sub(r"\s+", " ", line).strip()

        if line:
            lines.append(line)

    return lines


def extract_section(lines, start_text, end_text):
    start_index = -1
    end_index = len(lines)

    for i, line in enumerate(lines):
        if start_index == -1 and start_text in line:
            start_index = i

        elif start_index != -1 and end_text in line:
            end_index = i
            break

    if start_index == -1:
        return []

    return lines[start_index:end_index]


async def wait_for_suggestions():
    await page.evaluate("() => { window.suggestionCount = -1; }")

    await page.wait_for_function(
        """
        () => {
            const count = document.querySelectorAll(
                '#city_search_forecastautocomplete-list > div'
            ).length;

            if (count === 0) return false;

            const stable = window.suggestionCount === count;
            window.suggestionCount = count;

            return stable;
        }
        """,
        timeout=8000,
        polling=200
    )


@mcp.tool()
async def open_weather_forecast_israel() -> str:
    global playwright, browser, page

    async with browser_lock:
        try:
            if page is not None and not page.is_closed():
                if page.url.startswith(FORECAST_URL):
                    return "Weather forecast website is already open."

            if playwright is None:
                playwright = await async_playwright().start()

            if browser is None or not browser.is_connected():
                browser = await playwright.chromium.launch(
                    headless=False
                )

            page = await browser.new_page()

            await page.goto(
                FORECAST_URL,
                wait_until="commit",
                timeout=60000
            )

            await page.locator(SEARCH_INPUT).wait_for(
                state="visible",
                timeout=60000
            )

            return (
                "Israeli weather forecast website opened successfully. "
                "Page title: " + await page.title()
            )

        except PlaywrightTimeout:
            return "Timeout while opening the website or locating the search field."

        except Exception as e:
            return f"Error opening the website: {str(e)}"


@mcp.tool()
async def enter_weather_forecast_city_israel(city: str) -> str:
    global page, last_city

    async with browser_lock:
        if page is None or page.is_closed():
            return "Please open the weather forecast website first."

        city = city.strip()

        if not city:
            return "Please provide a city name."

        try:
            search_box = page.locator(SEARCH_INPUT)

            await search_box.wait_for(
                state="visible",
                timeout=15000
            )

            try:
                await page.wait_for_load_state(
                    "load",
                    timeout=8000
                )
            except PlaywrightTimeout:
                pass

            suggestions_found = False

            for attempt in range(3):
                await search_box.click()
                await search_box.fill("")

                await search_box.press_sequentially(
                    city,
                    delay=90
                )

                try:
                    await wait_for_suggestions()
                    suggestions_found = True
                    break

                except PlaywrightTimeout:
                    if attempt < 2:
                        await page.wait_for_timeout(700)

            if not suggestions_found:
                return (
                    f"No suggestions appeared for '{city}'. "
                    "Check the city name or try again."
                )

            items = page.locator(SUGGESTION_ITEMS)
            count = await items.count()

            suggestions = []

            for i in range(count):
                suggestion = await items.nth(i).inner_text()
                suggestion = re.sub(r"\s+", " ", suggestion).strip()
                suggestions.append(suggestion)

            last_city = city

            result = "\n".join(
                f"{i}. {name}"
                for i, name in enumerate(suggestions)
            )

            return (
                f"Suggestions for {city}:\n{result}\n"
                "Call select_weather_forecast_city_israel "
                "to select the first result."
            )

        except PlaywrightTimeout:
            return "Timeout while searching for the city."

        except PlaywrightError as e:
            return f"Browser error while searching: {str(e)}"

        except Exception as e:
            return f"Error searching for the city: {str(e)}"


@mcp.tool()
async def select_weather_forecast_city_israel() -> str:
    global page

    async with browser_lock:
        if page is None or page.is_closed():
            return "Please open the weather forecast website first."

        try:
            items = page.locator(SUGGESTION_ITEMS)
            count = await items.count()

            if count == 0:
                return (
                    "No city suggestions found. "
                    "Call enter_weather_forecast_city_israel first."
                )

            first_result = items.first

            selected_name = re.sub(
                r"\s+",
                " ",
                (await first_result.inner_text()).strip()
            )

            old_url = page.url

            await first_result.click()

            await page.wait_for_function(
                "(oldUrl) => window.location.href !== oldUrl",
                arg=old_url,
                timeout=30000
            )

            await page.locator("h1").first.wait_for(
                state="visible",
                timeout=30000
            )

            return (
                f"Selected the first result: {selected_name}\n"
                f"Forecast page: {page.url}\n"
                "The city's forecast page has loaded successfully."
            )

        except PlaywrightTimeout:
            return "Timeout while selecting the city or loading its forecast."

        except Exception as e:
            return f"Error selecting the city: {str(e)}"


@mcp.tool()
async def extract_weather_forecast_israel() -> str:
    global page

    async with browser_lock:
        if page is None or page.is_closed():
            return "Please open the website and select a city first."

        try:
            if page.url.rstrip("/").endswith("/forecast"):
                return "Please select a city before extracting the forecast."

            content = await page.locator("body").inner_text()
            lines = clean_lines(content)

            # Current weather conditions
            current = extract_section(
                lines,
                "תחנה:",
                "Chart"
            )

            # Weekly forecast data displayed in the chart
            weekly = extract_section(
                lines,
                "Chart",
                "End of interactive chart."
            )

            # Hourly forecast
            hourly = extract_section(
                lines,
                "מזג אוויר שעתי",
                "מזג אויר -"
            )

            # Remove chart interface descriptions
            weekly = [
                line for line in weekly
                if not line.startswith("Combination chart")
                and not line.startswith("The chart has")
            ]

            result = []

            result.append("ISRAEL WEATHER FORECAST")
            result.append(f"Source: {page.url}")

            result.append("\nCURRENT WEATHER")
            if current:
                result.extend(current)
            else:
                result.append("Current weather information was not found.")

            result.append("\nWEEKLY FORECAST")
            if weekly:
                result.extend(weekly)
            else:
                result.append("Weekly forecast information was not found.")

            result.append("\nHOURLY FORECAST")
            if hourly:
                result.extend(hourly)
            else:
                result.append("Hourly forecast information was not found.")

            return "\n".join(result)[:12000]

        except Exception as e:
            return f"Error extracting forecast information: {str(e)}"


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
