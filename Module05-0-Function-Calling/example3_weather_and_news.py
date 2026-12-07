import requests
import json
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_weather(latitude, longitude):
    response = requests.get(
        f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
    )
    data = response.json()
    return data["current"]["temperature_2m"]

get_weather_schema = {
    "name": "get_weather",
    "description": "Get current temperature for provided coordinates in celsius.",
    "parameters": {
        "type": "object",
        "properties": {"latitude": {"type": "number"}, "longitude": {"type": "number"}},
        "required": ["latitude", "longitude"],
        "additionalProperties": False,
    },
    "strict": True,
}

# Define the `get_news` function to retrieve news articles based on a given topic
news_api_key = os.getenv("NEWS_API_KEY")  # add NEWS_API_KEY=... to your .env file
def get_news(topic):
    print(f"In get news about {topic}")
    url = (
        f"https://newsapi.org/v2/everything?q={topic}&apiKey={news_api_key}&pageSize=5"
    )
    try:
        response = requests.get(url)
        if response.status_code == 200:
            news = json.dumps(response.json(), indent=4)
            news_json = json.loads(news)

            # Access all the fields == loop through
            status = news_json["status"]
            total_results = news_json["totalResults"]
            articles = news_json["articles"]
            final_news = []

            # Loop through articles
            for article in articles:
                source_name = article["source"]["name"]
                author = article["author"]
                title = article["title"]
                description = article["description"]
                url = article["url"]
                content = article["content"]
                title_description = f"""
                   Title: {title},
                   Author: {author},
                   Source: {source_name},
                   Description: {description},
                   URL: {url},
                   Content: {content}
                """
                final_news.append(title_description)
            return final_news
        else:
            return []
    except requests.exceptions.RequestException as e:
        return f"Error occurred during API Request: {e}"

get_news_schema = {
        "name": "get_news",
        "description": "Get news articles based on a given topic.",
        "parameters": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"}
            },
            "required": ["topic"],
            "additionalProperties": False
        },
        "strict": True
    }

tools = [{"type": "function", **get_weather_schema}, {"type": "function", **get_news_schema}]

inputs = [
    {
        "role": "user",
        "content": "What's the best clothing based on weather in Paris and Mumbai today? Also let me know the latest news about these cities.",
    }
]

previous_response_Id = None
while True:
    response = client.responses.create(
        model="gpt-6-luna",
        input=inputs,
        previous_response_id=previous_response_Id,
        tools=tools,
    )
    previous_response_Id = response.id
    if response.output_text:
        print(response.output_text)
        break

    inputs = []
    for item in response.output:
        if item.type == "function_call":
            args = json.loads(item.arguments)
            if item.name == "get_weather":
                result = get_weather(args["latitude"], args["longitude"])
            elif item.name == "get_news":
                result = get_news(args["topic"])
            inputs.append(
                {
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": str(result),
                }
            )
