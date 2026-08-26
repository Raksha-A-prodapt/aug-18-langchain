# import os
# import requests
# from dotenv import load_dotenv
# from langchain_core.tools import tool

# load_dotenv()

# API_KEY = os.getenv("REST_COUNTRIES_API_KEY")

# BASE_URL = "https://api.restcountries.com/countries/v5"


# @tool
# def get_country_info(country: str) -> dict:
#     """
#     Get information about a country from the REST Countries API.

#     Use this tool when the user asks about a country's
#     capital, population, currency, languages, region,
#     borders, timezone, or other country information.
#     """

#     url = f"{BASE_URL}/names.common/{country}"

#     headers = {
#         "Authorization": f"Bearer {API_KEY}"
#     }

#     response = requests.get(url, headers=headers, timeout=10)
#     response.raise_for_status()

#     result = response.json()

#     # Extract only useful information from the huge API response
#     objects = result.get("data", {}).get("objects", [])

#     if not objects:
#         return {
#             "error": f"Country '{country}' was not found."
#         }

#     data = objects[0]

#     return {
#         "country": data.get("names", {}).get("common"),
#         "official_name": data.get("names", {}).get("official"),
#         "capital": (
#             data.get("capitals", [{}])[0].get("name")
#             if data.get("capitals")
#             else None
#         ),
#         "region": data.get("region"),
#         "subregion": data.get("subregion"),
#         "population": data.get("population"),
#         "area_km2": data.get("area", {}).get("kilometers"),
#         "continent": (
#             data.get("continents", [None])[0]
#             if data.get("continents")
#             else None
#         ),
#         "currency": (
#             data.get("currencies", [{}])[0].get("name")
#             if data.get("currencies")
#             else None
#         ),
#         "currency_code": (
#             data.get("currencies", [{}])[0].get("code")
#             if data.get("currencies")
#             else None
#         ),
#         "currency_symbol": (
#             data.get("currencies", [{}])[0].get("symbol")
#             if data.get("currencies")
#             else None
#         ),
#         "languages": [
#             language.get("name")
#             for language in data.get("languages", [])
#         ],
#         "borders": data.get("borders", []),
#         "calling_code": (
#             data.get("calling_codes", [None])[0]
#             if data.get("calling_codes")
#             else None
#         ),
#         "timezone": (
#             data.get("timezones", [None])[0]
#             if data.get("timezones")
#             else None
#         ),
#         "driving_side": data.get("cars", {}).get("driving_side"),
#         "landlocked": data.get("landlocked"),
#         "government_type": data.get("government_type"),
#         "flag": data.get("flag", {}).get("emoji"),
#     }

from agent import run_agent


def main():

    print("=" * 60)
    print("COUNTRY INFORMATION AI AGENT")
    print("=" * 60)

    print("Type 'exit' to stop.\n")

    while True:

        user_input = input("You: ")

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        try:

            answer = run_agent(user_input)

            print("\nAgent:")
            print(answer)
            print()

        except Exception as e:

            print("\nERROR:")
            print(e)


if __name__ == "__main__":
    main()