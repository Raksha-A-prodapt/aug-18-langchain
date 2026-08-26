# import os
# import requests

# from dotenv import load_dotenv
# from langchain_core.tools import tool

# load_dotenv()

# REST_COUNTRIES_API_KEY = os.getenv("REST_COUNTRIES_API_KEY")


# @tool
# def get_country_info(iso_code: str) -> dict:
#     """
#     Get country information using an ISO alpha-3 code.

#     Examples:
#     IND = India
#     CAN = Canada
#     JPN = Japan
#     DEU = Germany
#     USA = United States
#     """

#     iso_code = iso_code.strip().upper()

#     if not REST_COUNTRIES_API_KEY:
#         return {
#             "success": False,
#             "error": "REST_COUNTRIES_API_KEY is missing from .env"
#         }

#     url = (
#         f"https://api.restcountries.com/"
#         f"countries/v5/codes.alpha_3/{iso_code}"
#     )

#     headers = {
#         "Authorization": f"Bearer {REST_COUNTRIES_API_KEY}"
#     }

#     print(f"[TOOL] Calling REST Countries with ISO: {iso_code}")

#     try:
#         response = requests.get(
#             url,
#             headers=headers,
#             timeout=30
#         )

#         print(f"[TOOL] API status: {response.status_code}")

#         if response.status_code != 200:
#             return {
#                 "success": False,
#                 "status_code": response.status_code,
#                 "error": response.text
#             }

#         return response.json()

#     except requests.exceptions.Timeout:
#         return {
#             "success": False,
#             "error": "REST Countries API request timed out."
#         }

#     except requests.exceptions.RequestException as e:
#         return {
#             "success": False,
#             "error": str(e)
#         }


# # ============================================================
# # DIRECT TEST
# # ============================================================

# if __name__ == "__main__":

#     print("API KEY EXISTS:", bool(REST_COUNTRIES_API_KEY))

#     result = get_country_info.invoke({
#         "iso_code": "IND"
#     })

#     print(result)

#########################

###########################
##############################
import os
import requests

from dotenv import load_dotenv
from langchain_core.tools import tool


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


# ============================================================
# REST COUNTRIES API
# ============================================================

REST_COUNTRIES_API_KEY = os.getenv(
    "REST_COUNTRIES_API_KEY"
)


# ============================================================
# CURRENCY API
# ============================================================

# Frankfurter does not require an API key.
# It is used by exchange_rate_tool.


# ============================================================
# COUNTRY INFORMATION TOOL
# ============================================================

@tool
def get_country_info(iso_code: str) -> dict:
    """
    Get country information using an ISO alpha-3 code.

    Examples:
    IND = India
    CAN = Canada
    JPN = Japan
    DEU = Germany
    USA = United States
    """

    iso_code = iso_code.strip().upper()


    # --------------------------------------------------------
    # Check API key
    # --------------------------------------------------------

    if not REST_COUNTRIES_API_KEY:

        return {
            "success": False,
            "error": (
                "REST_COUNTRIES_API_KEY "
                "is missing from .env"
            )
        }


    # --------------------------------------------------------
    # REST Countries API URL
    # --------------------------------------------------------

    url = (
        "https://api.restcountries.com/"
        f"countries/v5/codes.alpha_3/{iso_code}"
    )


    # --------------------------------------------------------
    # Authorization
    # --------------------------------------------------------

    headers = {
        "Authorization":
            f"Bearer {REST_COUNTRIES_API_KEY}"
    }


    print(
        f"[TOOL] Calling REST Countries "
        f"with ISO: {iso_code}"
    )


    # --------------------------------------------------------
    # API REQUEST
    # --------------------------------------------------------

    try:

        response = requests.get(
            url,
            headers=headers,
            timeout=30
        )


        print(
            f"[TOOL] API status: "
            f"{response.status_code}"
        )


        # ----------------------------------------------------
        # API ERROR
        # ----------------------------------------------------

        if response.status_code != 200:

            return {
                "success": False,
                "status_code":
                    response.status_code,
                "error":
                    response.text
            }


        # ----------------------------------------------------
        # SUCCESS
        # ----------------------------------------------------

        return response.json()


    except requests.exceptions.Timeout:

        return {
            "success": False,
            "error":
                "REST Countries API request timed out."
        }


    except requests.exceptions.RequestException as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# EXCHANGE RATE TOOL
# ============================================================

@tool
def exchange_rate_tool(
    from_currency: str,
    to_currency: str
) -> dict:
    """
    Get the latest available exchange rate between
    two currencies.

    Examples:

    USD -> INR
    EUR -> USD
    GBP -> INR
    JPY -> USD
    """

    from_currency = (
        from_currency
        .strip()
        .upper()
    )

    to_currency = (
        to_currency
        .strip()
        .upper()
    )


    print("\n[TOOL] exchange_rate_tool")

    print(
        "[TOOL] From currency:",
        from_currency
    )

    print(
        "[TOOL] To currency:",
        to_currency
    )


    # --------------------------------------------------------
    # Validate currency codes
    # --------------------------------------------------------

    if len(from_currency) != 3:

        return {
            "success": False,
            "error":
                "Source currency must be "
                "a 3-letter ISO currency code."
        }


    if len(to_currency) != 3:

        return {
            "success": False,
            "error":
                "Target currency must be "
                "a 3-letter ISO currency code."
        }


    # --------------------------------------------------------
    # Frankfurter API
    # --------------------------------------------------------

    url = (
        "https://api.frankfurter.dev/v2/"
        f"rate/{from_currency}/{to_currency}"
    )


    print(
        "[TOOL] Calling exchange rate API..."
    )


    # --------------------------------------------------------
    # API REQUEST
    # --------------------------------------------------------

    try:

        response = requests.get(
            url,
            timeout=30
        )


        print(
            "[TOOL] API status:",
            response.status_code
        )


        # ----------------------------------------------------
        # API ERROR
        # ----------------------------------------------------

        if response.status_code != 200:

            return {
                "success": False,
                "status_code":
                    response.status_code,
                "error":
                    response.text
            }


        # ----------------------------------------------------
        # PARSE RESPONSE
        # ----------------------------------------------------

        data = response.json()


        rate = data.get("rate")

        date = data.get("date")


        if rate is None:

            return {
                "success": False,
                "error":
                    "Exchange rate was not "
                    "returned by the API."
            }


        # ----------------------------------------------------
        # RESULT
        # ----------------------------------------------------

        result = {

            "success": True,

            "from_currency":
                from_currency,

            "to_currency":
                to_currency,

            "rate":
                rate,

            "date":
                date
        }


        print(
            "[TOOL] Exchange rate:",
            rate
        )

        print(
            "[TOOL] Rate date:",
            date
        )


        return result


    except requests.exceptions.Timeout:

        return {
            "success": False,
            "error":
                "Exchange rate API request timed out."
        }


    except requests.exceptions.RequestException as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# CALCULATOR TOOL
# ============================================================

@tool
def calculator_tool(
    amount: float,
    exchange_rate: float
) -> dict:
    """
    Calculate the converted currency amount.

    Formula:

        amount × exchange_rate

    Example:

        amount = 100
        exchange_rate = 83.50

        result = 8350
    """

    print("\n[TOOL] calculator_tool")


    print(
        "[TOOL] Amount:",
        amount
    )


    print(
        "[TOOL] Exchange rate:",
        exchange_rate
    )


    # --------------------------------------------------------
    # CALCULATION
    # --------------------------------------------------------

    try:

        converted_amount = (
            amount * exchange_rate
        )


        converted_amount = round(
            converted_amount,
            2
        )


        print(
            "[TOOL] Converted amount:",
            converted_amount
        )


        return {

            "success": True,

            "amount":
                amount,

            "exchange_rate":
                exchange_rate,

            "converted_amount":
                converted_amount
        }


    except Exception as e:

        print(
            "[TOOL ERROR]",
            repr(e)
        )


        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":


    # ========================================================
    # COUNTRY TOOL TEST
    # ========================================================

    print("\n==========================================")
    print("COUNTRY TOOL TEST")
    print("==========================================")


    print(
        "API KEY EXISTS:",
        bool(REST_COUNTRIES_API_KEY)
    )


    result = get_country_info.invoke({
        "iso_code": "IND"
    })


    print("\nCountry result:")

    print(result)


    # ========================================================
    # EXCHANGE RATE TOOL TEST
    # ========================================================

    print("\n==========================================")
    print("EXCHANGE RATE TOOL TEST")
    print("==========================================")


    rate_result = exchange_rate_tool.invoke({

        "from_currency": "USD",

        "to_currency": "INR"

    })


    print("\nExchange rate result:")

    print(rate_result)


    # ========================================================
    # CALCULATOR TOOL TEST
    # ========================================================

    print("\n==========================================")
    print("CALCULATOR TOOL TEST")
    print("==========================================")


    if rate_result.get("success"):

        calculation_result = calculator_tool.invoke({

            "amount": 100,

            "exchange_rate":
                rate_result["rate"]

        })


        print("\nCalculation result:")

        print(calculation_result)