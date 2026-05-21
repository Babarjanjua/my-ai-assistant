import ast
import json
import operator
import os
import statistics
from datetime import datetime

import requests
from dotenv import load_dotenv

try:
    from tavily import TavilyClient
except ImportError:
    TavilyClient = None


load_dotenv()


# -----------------------------
# Safe Calculator Tool
# -----------------------------
def calculate(expression):
    """
    Safely evaluate basic mathematical expressions.
    Supports: +, -, *, /, %, **, and parentheses.
    """

    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    def eval_node(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in allowed_operators:
            left = eval_node(node.left)
            right = eval_node(node.right)
            return allowed_operators[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in allowed_operators:
            operand = eval_node(node.operand)
            return allowed_operators[type(node.op)](operand)

        raise ValueError("Unsupported or unsafe expression.")

    try:
        parsed_expression = ast.parse(expression, mode="eval")
        result = eval_node(parsed_expression.body)

        return json.dumps({
            "expression": expression,
            "result": result
        })

    except Exception as e:
        return json.dumps({
            "error": str(e)
        })


# -----------------------------
# Web Search Tool
# -----------------------------
def web_search(query):
    """
    Live web search using Tavily if TAVILY_API_KEY is available.
    Falls back to mock search if key/package is missing.
    """

    tavily_api_key = os.getenv("TAVILY_API_KEY")

    if tavily_api_key and TavilyClient is not None:
        try:
            client = TavilyClient(api_key=tavily_api_key)

            response = client.search(
                query=query,
                max_results=3,
                search_depth="basic"
            )

            results = []

            for item in response.get("results", []):
                results.append({
                    "title": item.get("title"),
                    "url": item.get("url"),
                    "content": item.get("content")
                })

            return json.dumps({
                "mode": "live",
                "query": query,
                "results": results
            })

        except Exception as e:
            return json.dumps({
                "mode": "live_failed",
                "query": query,
                "error": str(e),
                "fallback": _mock_web_search(query)
            })

    return json.dumps({
        "mode": "mock",
        "query": query,
        "results": _mock_web_search(query)
    })


def _mock_web_search(query):
    """
    Mock search results for assignment fallback.
    """

    mock_results = {
        "python": "Python is widely used for automation, data science, web development, and AI.",
        "openai": "OpenAI develops AI models and tools used for chatbots, coding, automation, and generative AI.",
        "artificial intelligence": "Artificial intelligence enables machines to perform tasks such as reasoning, prediction, language understanding, and automation.",
        "ai in healthcare": "AI in healthcare supports clinical decision-making, medical image analysis, patient monitoring, and workflow automation.",
        "remote work": "Remote work improves flexibility but requires strong communication, documentation, and time management.",
        "climate change": "Climate change refers to long-term shifts in climate patterns, largely linked to greenhouse gas emissions."
    }

    normalized_query = query.lower().strip()

    return mock_results.get(
        normalized_query,
        f"No mock result found for '{query}'. Add TAVILY_API_KEY for live search."
    )


# -----------------------------
# Data Analyzer Tool
# -----------------------------
def analyze_data(numbers):
    """
    Analyze a list of numbers and return useful statistics.
    """

    try:
        if not numbers:
            raise ValueError("No numbers provided.")

        cleaned_numbers = [float(num) for num in numbers]

        analysis = {
            "count": len(cleaned_numbers),
            "sum": round(sum(cleaned_numbers), 2),
            "average": round(statistics.mean(cleaned_numbers), 2),
            "maximum": max(cleaned_numbers),
            "minimum": min(cleaned_numbers)
        }

        if len(cleaned_numbers) > 1:
            analysis["median"] = statistics.median(cleaned_numbers)
            analysis["range"] = round(max(cleaned_numbers) - min(cleaned_numbers), 2)

        return json.dumps(analysis)

    except Exception as e:
        return json.dumps({
            "error": str(e)
        })


# -----------------------------
# Weather Tool
# -----------------------------
def get_weather(location):
    """
    Live weather using OpenWeather if OPENWEATHER_API_KEY is available.
    Falls back to mock weather if key is missing or API fails.
    """

    openweather_api_key = os.getenv("OPENWEATHER_API_KEY")

    if openweather_api_key:
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"

            params = {
                "q": location,
                "appid": openweather_api_key,
                "units": "metric"
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            return json.dumps({
                "mode": "live",
                "location": data.get("name", location),
                "country": data.get("sys", {}).get("country"),
                "temperature_celsius": data.get("main", {}).get("temp"),
                "feels_like_celsius": data.get("main", {}).get("feels_like"),
                "humidity_percent": data.get("main", {}).get("humidity"),
                "condition": data.get("weather", [{}])[0].get("description"),
                "wind_speed": data.get("wind", {}).get("speed"),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        except Exception as e:
            return json.dumps({
                "mode": "live_failed",
                "location": location,
                "error": str(e),
                "fallback": _mock_weather(location)
            })

    return json.dumps({
        "mode": "mock",
        "location": location,
        "weather": _mock_weather(location)
    })


def _mock_weather(location):
    """
    Mock weather fallback for common Pakistani cities.
    """

    weather_data = {
        "karachi": "Humid, 30°C, Overcast",
        "lahore": "Warm, 32°C, Partly cloudy",
        "multan": "Hot, 38°C, Sunny",
        "islamabad": "Pleasant, 27°C, Clear sky",
        "rawalpindi": "Mild, 28°C, Clear"
    }

    normalized_location = location.lower().strip()

    return weather_data.get(
        normalized_location,
        "Unknown location. Add OPENWEATHER_API_KEY for live weather."
    )