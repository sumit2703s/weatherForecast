from mcp.server.fastmcp import FastMCP
from tools import get_forecast, get_current_weather, get_air_quality

# Initialize FastMCP server
mcp = FastMCP("weather")


@mcp.tool()
async def forecast(latitude: float, longitude: float) -> str:
    """Get weather forecast for any location worldwide.

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    return await get_forecast(latitude, longitude)


@mcp.tool()
async def current_weather(city: str, country_code: str = "") -> str:
    """Get current weather for a city (worldwide support).

    Args:
        city: City name (e.g., "Mumbai", "New York", "Tokyo")
        country_code: Optional 2-letter country code (e.g., "IN", "US", "JP")
    """
    return await get_current_weather(city, country_code)


@mcp.tool()
async def air_quality(latitude: float, longitude: float) -> str:
    """Get air quality index for a location (worldwide).

    Args:
        latitude: Latitude of the location
        longitude: Longitude of the location
    """
    return await get_air_quality(latitude, longitude)


def run_server():
    """Run the MCP server."""
    mcp.run(transport='stdio')