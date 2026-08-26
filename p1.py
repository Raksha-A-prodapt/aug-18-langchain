"""
Simple tool-calling agent - no LangChain, no LangGraph.

Implements a small `@tool` decorator from scratch (no library) that:
  - registers the function so the agent loop can call it by name
  - auto-builds the JSON schema the model needs, from type hints + docstring

Talks directly to the training gateway's OpenAI-compatible /v1/chat/completions
endpoint using the standard "tools" (function calling) format, and runs its own
agent loop: send messages -> if the model asks for a tool call, run the matching
Python function -> feed the result back -> repeat until the model gives a final answer.

Tools included:
  - get_coordinates(location)   -> Open-Meteo Geocoding API (no key)
  - get_weather(location)       -> Open-Meteo Forecast API (no key)
  - get_air_quality(location)   -> Open-Meteo Air Quality API (no key)
  - get_country_info(country)   -> REST Countries API (no key)
  - get_manga_info(title)       -> MangaDex API (no key)

Run:
    python gateway_agent.py
"""

import inspect
import json
import requests

# ── Gateway config ───────────────────────────────────────────────────────────
GATEWAY_URL = "https://keygateway1.arshnivlabs.com"
LEARNER_KEY = "pubatch29"

HEADERS = {
    "Authorization": f"Bearer {LEARNER_KEY}",
    "Content-Type": "application/json",
}


# ── Minimal @tool decorator (no LangChain) ──────────────────────────────────
# Registers the function in TOOL_REGISTRY and builds an OpenAI-style JSON
# schema from its type hints + docstring, so a plain function is all you need
# to write to add a new tool - the schema and dispatch wiring are automatic.
#
# IMPORTANT: do NOT import anything called `tool` later in this file
# (e.g. `from langchain_core.tools import tool`) - that would shadow this
# decorator, silently stop registering new tools in TOOL_REGISTRY/TOOL_SCHEMAS,
# and the gateway would never be told the tools exist -> model never calls
# them -> the print()s inside them never fire. This bit us once already.

TOOL_REGISTRY: dict[str, callable] = {}
TOOL_SCHEMAS: list[dict] = []

PYTHON_TYPE_TO_JSON = {
    str: "string",
    int: "integer",
    float: "number",
    bool: "boolean",
}


def tool(func):
    """Decorator: registers `func` as a callable tool and generates its schema."""
    name = func.__name__
    description = (inspect.getdoc(func) or "").strip()
    sig = inspect.signature(func)

    properties = {}
    required = []
    for param_name, param in sig.parameters.items():
        json_type = PYTHON_TYPE_TO_JSON.get(param.annotation, "string")
        properties[param_name] = {"type": json_type}
        if param.default is inspect.Parameter.empty:
            required.append(param_name)

    schema = {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
            },
        },
    }

    TOOL_REGISTRY[name] = func
    TOOL_SCHEMAS.append(schema)
    return func


# ── Tool implementations ─────────────────────────────────────────────────────
# Each @tool function's docstring is shown to the model as-is, so it decides
# when to call which tool.


@tool
def get_country_info(country: str) -> dict:
    """Look up a country by name and return its capital, population, region, languages, and currencies."""
    print(f"[TOOL] get_country_info called with country={country!r}")

    resp = requests.get(
        f"https://restcountries.com/v3.1/name/{country}",
        params={"fields": "name,capital,population,region,subregion,area,languages,currencies"},
        timeout=15,
    )

    if resp.status_code != 200:
        result = {
            "error": f"REST Countries API returned {resp.status_code}",
            "details": resp.text,
        }
        print(f"[TOOL] get_country_info result: {result}")
        return result

    data = resp.json()
    if not data:
        result = {"error": f"No country found for '{country}'"}
        print(f"[TOOL] get_country_info result: {result}")
        return result

    # REST Countries may return several matches - take the first.
    country_data = data[0]

    result = {
        "name": country_data.get("name", {}).get("common"),
        "capital": country_data.get("capital"),
        "population": country_data.get("population"),
        "region": country_data.get("region"),
        "subregion": country_data.get("subregion"),
        "area": country_data.get("area"),
        "languages": country_data.get("languages"),
        "currencies": country_data.get("currencies"),
    }

    print(f"[TOOL] get_country_info result: {result}")
    return result


@tool
def get_coordinates(location: str) -> dict:
    """Look up latitude/longitude for a place name, e.g. 'Chennai' or 'Paris, France'."""
    print(f"[TOOL] get_coordinates called with location={location!r}")
    resp = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": location, "count": 1},
        timeout=15,
    )
    resp.raise_for_status()
    results = resp.json().get("results")
    if not results:
        result = {"error": f"No location found for '{location}'"}
        print(f"[TOOL] get_coordinates result: {result}")
        return result
    match = results[0]
    result = {
        "name": match["name"],
        "country": match.get("country"),
        "latitude": match["latitude"],
        "longitude": match["longitude"],
    }
    print(f"[TOOL] get_coordinates result: {result}")
    return result


def _get_coordinates_raw(location: str) -> dict:
    """Internal helper (plain function, not a registered tool) so other tools
    can reuse coordinate lookup without going through the agent/tool-call loop."""
    resp = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": location, "count": 1},
        timeout=15,
    )
    resp.raise_for_status()
    results = resp.json().get("results")
    if not results:
        return {"error": f"No location found for '{location}'"}
    match = results[0]
    return {
        "name": match["name"],
        "country": match.get("country"),
        "latitude": match["latitude"],
        "longitude": match["longitude"],
    }


@tool
def get_weather(location: str) -> dict:
    """Get the current weather (temperature, wind speed, conditions) for a place name."""
    print(f"[TOOL] get_weather called with location={location!r}")
    coords = _get_coordinates_raw(location)
    if "error" in coords:
        print(f"[TOOL] get_weather result: {coords}")
        return coords

    resp = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": coords["latitude"],
            "longitude": coords["longitude"],
            "current_weather": "true",
        },
        timeout=15,
    )
    resp.raise_for_status()
    current = resp.json().get("current_weather", {})
    result = {
        "location": coords["name"],
        "country": coords["country"],
        "temperature_C": current.get("temperature"),
        "windspeed_kmh": current.get("windspeed"),
        "weather_code": current.get("weathercode"),
        "observed_at": current.get("time"),
    }
    print(f"[TOOL] get_weather result: {result}")
    return result


@tool
def get_air_quality(location: str) -> dict:
    """Get current air quality / pollution data (PM2.5, PM10, ozone, US AQI) for a place name."""
    print(f"[TOOL] get_air_quality called with location={location!r}")
    coords = _get_coordinates_raw(location)
    if "error" in coords:
        print(f"[TOOL] get_air_quality result: {coords}")
        return coords

    resp = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={
            "latitude": coords["latitude"],
            "longitude": coords["longitude"],
            "current": "pm10,pm2_5,carbon_monoxide,ozone,us_aqi",
        },
        timeout=15,
    )
    resp.raise_for_status()
    current = resp.json().get("current", {})
    result = {
        "location": coords["name"],
        "country": coords["country"],
        "pm2_5": current.get("pm2_5"),
        "pm10": current.get("pm10"),
        "carbon_monoxide": current.get("carbon_monoxide"),
        "ozone": current.get("ozone"),
        "us_aqi": current.get("us_aqi"),
        "observed_at": current.get("time"),
    }
    print(f"[TOOL] get_air_quality result: {result}")
    return result


@tool
def get_manga_info(title: str) -> dict:
    """Search MangaDex for a manga by title and return its status, description, and tags."""
    print(f"[TOOL] get_manga_info called with title={title!r}")
    resp = requests.get(
        "https://api.mangadex.org/manga",
        params={
            "title": title,
            "limit": 1,
            "order[relevance]": "desc",
        },
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json().get("data")
    if not data:
        result = {"error": f"No manga found for '{title}'"}
        print(f"[TOOL] get_manga_info result: {result}")
        return result

    manga = data[0]
    attrs = manga["attributes"]
    titles = attrs.get("title", {})
    description = attrs.get("description", {}).get("en", "No description available")
    tags = [
        tag["attributes"]["name"].get("en")
        for tag in attrs.get("tags", [])
        if tag["attributes"]["name"].get("en")
    ]

    result = {
        "title": titles.get("en") or next(iter(titles.values()), title),
        "status": attrs.get("status"),
        "year": attrs.get("year"),
        "description": description[:300],  # trimmed so it doesn't blow up the context
        "tags": tags,
    }
    print(f"[TOOL] get_manga_info result: {result}")
    return result


# ── Gateway chat call ────────────────────────────────────────────────────────


DEBUG = True  # set False once you've confirmed tool calling works


def call_gateway_chat(messages: list) -> dict:
    """POST to the gateway's chat/completions endpoint with the tool schemas attached."""
    resp = requests.post(
        f"{GATEWAY_URL}/v1/chat/completions",
        headers=HEADERS,
        json={
            "messages": messages,
            "tools": TOOL_SCHEMAS,
            "tool_choice": "auto",  # some OpenAI-compatible gateways default this to "none"
            # No "model" key - gateway forces gpt-4o-mini server-side.
        },
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    if DEBUG:
        msg = data["choices"][0]["message"]
        print(f"[DEBUG] raw message: finish_reason={data['choices'][0].get('finish_reason')!r} "
              f"tool_calls={msg.get('tool_calls')!r} content={msg.get('content')!r}")
    return data


# ── Agent loop ───────────────────────────────────────────────────────────────


def run_agent(user_prompt: str, max_turns: int = 5) -> str:
    """
    Runs the request/tool-call loop by hand:
      1. Send the conversation to the model.
      2. If it responds with tool_calls, run each one locally (via TOOL_REGISTRY)
         and append the results.
      3. Repeat until the model returns a plain text answer (or max_turns is hit).
    """
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant with access to weather, air quality, "
                "country-info, and manga-info tools. You MUST call the matching tool "
                "for any question about weather, temperature, pollution/air quality, "
                "a country's capital/population/region/languages/currency, or a "
                "manga's status/description/tags - even if you think you already "
                "know the answer. Do not answer these from memory; always call the "
                "tool first and base your answer on its result. For anything else, "
                "answer directly without a tool."
            ),
        },
        {"role": "user", "content": user_prompt},
    ]

    for turn in range(max_turns):
        print(f"\n[AGENT] turn {turn + 1}: sending request to gateway...")
        response = call_gateway_chat(messages)
        message = response["choices"][0]["message"]

        tool_calls = message.get("tool_calls")

        if not tool_calls:
            print("[AGENT] model returned a final answer")
            return message.get("content", "")

        print(
            f"[AGENT] model wants to call: {[c['function']['name'] for c in tool_calls]}"
        )

        # The assistant's tool-call message must be included before the tool results
        messages.append(message)

        for call in tool_calls:
            name = call["function"]["name"]
            args = json.loads(call["function"]["arguments"] or "{}")

            fn = TOOL_REGISTRY.get(name)
            if fn is None:
                tool_result = {"error": f"Unknown tool '{name}'"}
            else:
                try:
                    tool_result = fn(**args)
                except Exception as exc:
                    tool_result = {"error": str(exc)}

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(tool_result),
                }
            )

    return "[AGENT] Max turns reached without a final answer."


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Custom tool-calling agent (weather/air-quality/country/manga). Type 'quit' to exit.\n")
    print(f"Registered tools: {list(TOOL_REGISTRY.keys())}\n")
    while True:
        prompt = input("You: ").strip()
        if prompt.lower() in {"quit", "exit"}:
            break
        if not prompt:
            continue
        answer = run_agent(prompt)
        print(f"\n[FINAL ANSWER] {answer}\n")