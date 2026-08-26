# import os
# import json
# import requests

# from dotenv import load_dotenv

# from langchain_openai import ChatOpenAI

# from langchain_core.messages import (
#     SystemMessage,
#     HumanMessage,
#     ToolMessage
# )

# from tools import (
#     get_country_info,
#     exchange_rate_tool,
#     calculator_tool
# )


# # ============================================================
# # LOAD ENVIRONMENT VARIABLES
# # ============================================================

# load_dotenv()


# # ============================================================
# # GATEWAY CONFIGURATION
# # ============================================================

# GATEWAY_URL = os.getenv("learner_gateway_url")

# GATEWAY_KEY = os.getenv("learner_gateway_key")


# if not GATEWAY_URL:
#     raise ValueError(
#         "learner_gateway_url is missing from .env"
#     )


# if not GATEWAY_KEY:
#     raise ValueError(
#         "learner_gateway_key is missing from .env"
#     )


# print(
#     "[CONFIG] Gateway URL:",
#     GATEWAY_URL
# )

# print(
#     "[CONFIG] Gateway key loaded:",
#     bool(GATEWAY_KEY)
# )


# # --------------------------------------------------------
# # CONNECTION CHECK
# # --------------------------------------------------------

# base_url = f"{GATEWAY_URL.rstrip('/')}/v1"

# print(f"[CONFIG] Gateway base URL: {base_url}")

# try:
#     health_url = f"{base_url}/models"

#     print(f"[CHECK] Testing gateway connectivity to: {health_url}")

#     resp = requests.get(
#         health_url,
#         headers={"Authorization": f"Bearer {GATEWAY_KEY}"},
#         timeout=10,
#     )

#     print(f"[CHECK] Status code: {resp.status_code}")

#     if resp.status_code >= 400:
#         print(
#             "[WARNING] Gateway returned status",
#             resp.status_code,
#             "- responses may fail."
#         )

# except Exception as e:
#     print("[WARNING] Gateway connectivity test failed:", repr(e))
#     print("[WARNING] Please verify your network and that the gateway URL and key are correct.")


# # ============================================================
# # LLM
# # ============================================================

# try:
#     llm = ChatOpenAI(
#         model="gpt-4o-mini",
#         api_key=GATEWAY_KEY,
#         base_url=base_url,
#         temperature=0
#     )
# except Exception as e:
#     print("[ERROR] Failed to construct ChatOpenAI client:", repr(e))
#     print("[ERROR] Check that the installed SDK version matches the gateway and that the base URL/key are correct.")
#     raise


# # ============================================================
# # ALL AGENT TOOLS
# # ============================================================

# tools = [
#     get_country_info,
#     exchange_rate_tool,
#     calculator_tool
# ]


# # ============================================================
# # TOOL MAP
# # ============================================================

# tool_map = {

#     "get_country_info":
#         get_country_info,

#     "exchange_rate_tool":
#         exchange_rate_tool,

#     "calculator_tool":
#         calculator_tool
# }


# # ============================================================
# # BIND ALL TOOLS TO LLM
# # ============================================================

# llm_with_tools = llm.bind_tools(
#     tools
# )


# # ============================================================
# # SYSTEM PROMPT
# # ============================================================

# SYSTEM_PROMPT = """

# You are a Country and Currency AI Agent.

# You can answer:

# 1. Country information questions
# 2. Currency conversion questions
# 3. Questions that require both country information
#    and currency conversion


# ============================================================
# AVAILABLE TOOLS
# ============================================================

# You have exactly three tools.

# ------------------------------------------------------------
# TOOL 1: get_country_info
# ------------------------------------------------------------

# Use this tool for country-related information.

# The tool requires:

# iso_code

# The ISO code must be ISO 3166-1 alpha-3.

# Examples:

# India -> IND
# Canada -> CAN
# Japan -> JPN
# Germany -> DEU
# France -> FRA
# Australia -> AUS
# United Kingdom -> GBR
# United States -> USA
# Brazil -> BRA
# China -> CHN


# ------------------------------------------------------------
# TOOL 2: exchange_rate_tool
# ------------------------------------------------------------

# Use this tool to get the latest available exchange rate
# between two currencies.

# It requires:

# from_currency
# to_currency

# Both must be 3-letter currency codes.

# Examples:

# USD = US Dollar
# INR = Indian Rupee
# EUR = Euro
# GBP = British Pound
# JPY = Japanese Yen
# CAD = Canadian Dollar
# AUD = Australian Dollar


# ------------------------------------------------------------
# TOOL 3: calculator_tool
# ------------------------------------------------------------

# Use this tool to calculate the converted amount.

# Formula:

# amount × exchange_rate


# ============================================================
# COUNTRY QUESTIONS
# ============================================================

# If the user asks anything about a country, use
# get_country_info.

# The user normally will not provide the ISO code.

# Understand the country name and convert it to the
# correct ISO alpha-3 code yourself.


# Example:

# User:
# "Tell me about India"

# Call:

# get_country_info(
#     iso_code="IND"
# )


# Example:

# User:
# "What is the capital of Japan?"

# Call:

# get_country_info(
#     iso_code="JPN"
# )


# Example:

# User:
# "What currency does Germany use?"

# Call:

# get_country_info(
#     iso_code="DEU"
# )


# Example:

# User:
# "Which languages are spoken in Canada?"

# Call:

# get_country_info(
#     iso_code="CAN"
# )


# IMPORTANT:

# Do not ask the user for the ISO code if the country
# can already be determined from their question.

# Do not invent country information.

# Always use get_country_info for country information.


# ============================================================
# CURRENCY CONVERSION
# ============================================================

# If the user asks to convert money between currencies,
# you MUST use BOTH currency tools.

# The order is:

# 1. exchange_rate_tool
# 2. calculator_tool


# Example:

# User:

# "Convert 100 USD to INR"


# FIRST call:

# exchange_rate_tool(
#     from_currency="USD",
#     to_currency="INR"
# )


# The tool will return an exchange rate.

# For example:

# {
#     "success": true,
#     "from_currency": "USD",
#     "to_currency": "INR",
#     "rate": 88.25,
#     "date": "2026-08-19"
# }


# Then call:

# calculator_tool(
#     amount=100,
#     exchange_rate=88.25
# )


# The calculator result should be used for the final answer.


# ============================================================
# NATURAL LANGUAGE CURRENCY NAMES
# ============================================================

# Understand natural language.

# Examples:

# dollars -> USD
# US dollars -> USD
# American dollars -> USD

# rupees -> INR
# Indian rupees -> INR

# euros -> EUR

# pounds -> GBP
# British pounds -> GBP

# yen -> JPY
# Japanese yen -> JPY

# Canadian dollars -> CAD
# Australian dollars -> AUD


# ============================================================
# COUNTRY + CURRENCY QUESTIONS
# ============================================================

# Some questions require multiple tools.

# Example:

# "Tell me the currency of Japan and convert 100 USD
# to that currency."


# First call:

# get_country_info(
#     iso_code="JPN"
# )


# Use the country information to determine that Japan
# uses JPY.

# Then call:

# exchange_rate_tool(
#     from_currency="USD",
#     to_currency="JPY"
# )


# Then call:

# calculator_tool(
#     amount=100,
#     exchange_rate=<rate returned by exchange tool>
# )


# Then provide the final answer.


# ============================================================
# ANOTHER COUNTRY + CURRENCY EXAMPLE
# ============================================================

# User:

# "What currency does India use and how much is
# 500 USD in Indian money?"


# First:

# get_country_info(
#     iso_code="IND"
# )


# Then:

# exchange_rate_tool(
#     from_currency="USD",
#     to_currency="INR"
# )


# Then:

# calculator_tool(
#     amount=500,
#     exchange_rate=<returned rate>
# )


# ============================================================
# IMPORTANT CALCULATION RULE
# ============================================================

# NEVER calculate the currency conversion yourself.

# NEVER invent an exchange rate.

# NEVER use an exchange rate from your own knowledge.

# The exchange_rate_tool provides the exchange rate.

# The calculator_tool performs the mathematical calculation.


# ============================================================
# TOOL ERROR HANDLING
# ============================================================

# If a tool returns:

# success = false

# do not invent an answer.

# Explain that the required information could not
# be retrieved.


# ============================================================
# FINAL ANSWER
# ============================================================

# After all required tools have completed, answer the user.

# Do not show raw JSON.

# Format the answer clearly.

# For currency conversions, include:

# - Original amount
# - Original currency
# - Exchange rate
# - Converted amount
# - Target currency
# - Rate date when available


# Example:

# 100 USD = 8,825 INR

# Exchange rate:
# 1 USD = 88.25 INR

# Rate date:
# 2026-08-19


# For country questions, provide the requested information
# from the country tool.

# Do not expose internal tool calls unless explicitly asked.


# ============================================================
# NON-COUNTRY / NON-CURRENCY QUESTIONS
# ============================================================

# If the question is unrelated to countries or currency
# conversion, answer normally without using these tools.

# """


# # ============================================================
# # AGENT FUNCTION
# # ============================================================

# def run_agent(user_input: str):

#     print("\n==========================================")
#     print("[AGENT] Starting AI Agent")
#     print("[USER]", user_input)
#     print("==========================================")


#     # --------------------------------------------------------
#     # CREATE MESSAGE HISTORY
#     # --------------------------------------------------------

#     messages = [

#         SystemMessage(
#             content=SYSTEM_PROMPT
#         ),

#         HumanMessage(
#             content=user_input
#         )

#     ]


#     # ========================================================
#     # AGENT LOOP
#     # ========================================================

#     while True:

#         # ====================================================
#         # SEND REQUEST TO LLM
#         # ====================================================

#         print(
#             "\n[AGENT] Sending request to LLM..."
#         )


#         try:

#             response = llm_with_tools.invoke(
#                 messages
#             )

#         except Exception as e:

#             print(
#                 "\n[ERROR] LLM request failed"
#             )

#             print(
#                 "[ERROR]",
#                 repr(e)
#             )

#             return (
#                 "Sorry, I could not connect "
#                 "to the AI model."
#             )


#         print(
#             "[AGENT] LLM response received"
#         )


#         # ====================================================
#         # DEBUG
#         # ====================================================

#         print(
#             "\n[DEBUG] LLM content:"
#         )

#         print(
#             response.content
#         )


#         print(
#             "\n[DEBUG] Tool calls:"
#         )

#         print(
#             response.tool_calls
#         )


#         # ====================================================
#         # ADD LLM RESPONSE TO HISTORY
#         # ====================================================

#         messages.append(
#             response
#         )


#         # ====================================================
#         # NO TOOL CALL
#         # ====================================================

#         if not response.tool_calls:

#             print(
#                 "\n[AGENT] No tool call"
#             )

#             print(
#                 "[AGENT] Final answer generated"
#             )

#             return response.content


#         # ====================================================
#         # PROCESS EVERY TOOL CALL
#         # ====================================================

#         for tool_call in response.tool_calls:

#             tool_name = tool_call["name"]

#             tool_args = tool_call["args"]

#             tool_call_id = tool_call["id"]


#             print(
#                 "\n=========================================="
#             )

#             print(
#                 "[AGENT] TOOL CALL"
#             )

#             print(
#                 "=========================================="
#             )


#             print(
#                 "[AGENT] Tool:",
#                 tool_name
#             )


#             print(
#                 "[AGENT] Arguments:",
#                 tool_args
#             )


#             # =================================================
#             # FIND TOOL
#             # =================================================

#             tool = tool_map.get(
#                 tool_name
#             )


#             if tool is None:

#                 print(
#                     "[ERROR] Unknown tool:",
#                     tool_name
#                 )

#                 tool_result = {

#                     "success": False,

#                     "error":
#                         f"Unknown tool: {tool_name}"

#                 }


#             else:

#                 # =============================================
#                 # EXECUTE TOOL
#                 # =============================================

#                 try:

#                     print(
#                         "[AGENT] Executing tool..."
#                     )


#                     tool_result = tool.invoke(
#                         tool_args
#                     )


#                     print(
#                         "[AGENT] Tool execution successful"
#                     )


#                 except Exception as e:

#                     print(
#                         "[ERROR] Tool execution failed"
#                     )

#                     print(
#                         "[ERROR]",
#                         repr(e)
#                     )


#                     tool_result = {

#                         "success": False,

#                         "error": str(e)

#                     }


#             # =================================================
#             # PRINT TOOL RESULT
#             # =================================================

#             print(
#                 "\n[AGENT] Tool result received"
#             )


#             print(
#                 "[AGENT] Result:"
#             )


#             print(
#                 tool_result
#             )


#             # =================================================
#             # CONVERT RESULT TO STRING
#             # =================================================

#             if isinstance(
#                 tool_result,
#                 dict
#             ):

#                 tool_content = json.dumps(
#                     tool_result
#                 )

#             else:

#                 tool_content = str(
#                     tool_result
#                 )


#             # =================================================
#             # SEND TOOL RESULT BACK TO LLM
#             # =================================================

#             messages.append(

#                 ToolMessage(

#                     content=tool_content,

#                     tool_call_id=
#                         tool_call_id

#                 )

#             )


#             print(
#                 "[AGENT] Tool result added "
#                 "to conversation"
#             )


#             print(
#                 "[AGENT] Sending result "
#                 "back to LLM..."
#             )