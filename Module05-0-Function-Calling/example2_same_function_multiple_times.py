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

tools = [{"type": "function", **get_weather_schema}]

inputs = [
    {
        "role": "user",
        "content": "What's the best clothing based on weather in Paris and Mumbai today?",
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
            print(item)
            print(args)
            if item.name == "get_weather":
                result = get_weather(args["latitude"], args["longitude"])
            inputs.append(
                {
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": str(result),
                }
            )
