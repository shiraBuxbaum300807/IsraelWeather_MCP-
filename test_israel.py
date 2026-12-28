
import asyncio
from client import MCPClient


async def main():
    client = MCPClient("./weather_Israel.py")

    try:
        await client.connect_to_server()

        print("\n1. Opening website...")
        result = await client.session.call_tool(
            "open_weather_forecast_israel", {}
        )
        print(result.content)

        print("\n2. Searching for Jerusalem...")
        result = await client.session.call_tool(
            "enter_weather_forecast_city_israel",
            {"city": "ירושלים"}
        )
        print(result.content)

        print("\n3. Selecting city...")
        result = await client.session.call_tool(
            "select_weather_forecast_city_israel", {}
        )
        print(result.content)

        print("\n4. Extracting forecast...")
        result = await client.session.call_tool(
            "extract_weather_forecast_israel", {}
        )
        print(result.content)

        print("\nTest completed!")

    except Exception as e:
        print(f"\nTest error: {e}")

    finally:
        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
