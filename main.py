# main.py
import time
from datetime import datetime, timedelta
import requests
from dotenv import load_dotenv
import os

from data_manager import DataManager
from flight_search import FlightSearch
from flight_data import find_cheapest_flight

load_dotenv()

# ========= ENV =========
AMADEUS_AUTH_ENDPOINT = os.getenv("AMADEUS_AUTH_ENDPOINT")
AMADEUS_API_KEY = os.getenv("AMADEUS_API_KEY")
AMADEUS_API_SECRET = os.getenv("AMADEUS_API_SECRET")

SHEETY_ENDPOINT = os.getenv("SHEETY_ENDPOINT")
SHEETY_AUTH = os.getenv("SHEETY_AUTH")
AMADEUS_TEST_ENDPOINT = os.getenv("AMADEUS_TEST_ENDPOINT")
AMADEUS_FLIGHTSEARCH_ENDPOINT = os.getenv("AMADEUS_FLIGHTSEARCH_ENDPOINT")

def get_auth_token(apikey, api_secret, api_endpoint):
    token_header = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    token_params = {
        "grant_type": "client_credentials",
        "client_id": apikey,
        "client_secret": api_secret,
    }
    token_request = requests.post(url=api_endpoint, data=token_params, headers=token_header, timeout=30)
    token_request.raise_for_status()
    token_info = token_request.json()
    return token_info["access_token"]

# ========= Auth =========
access_token = get_auth_token(AMADEUS_API_KEY, AMADEUS_API_SECRET, AMADEUS_AUTH_ENDPOINT)

# ========= Data setup =========
data_manager = DataManager(SHEETY_ENDPOINT, SHEETY_AUTH)
sheet_data = data_manager.get_googlesheet_data()

# Create flight search client with your endpoints + token
flight_search = FlightSearch(
    endpoint=AMADEUS_TEST_ENDPOINT,
    access_token=access_token,
    cities=[row["city"] for row in sheet_data],
    sheet_data=sheet_data,
    flight_search_endpoint=AMADEUS_FLIGHTSEARCH_ENDPOINT
)

# ========= Update IATA codes if missing =========
any_missing = any((row.get("iataCode", "") == "" for row in sheet_data))
if any_missing:
    print("Some IATA codes are missing; fetching...")
    # Option A (tutor-style: look up each city one-by-one)
    updated_codes = []
    for row in sheet_data:
        code = row.get("iataCode", "")
        if not code:
            code = flight_search.get_destination_code(row["city"])
            # Gentle pacing to avoid rate limits
            time.sleep(1.5)
        updated_codes.append(code)

    # Write back to sheet using your original helper
    data_manager.insert_iata_codes(updated_codes)

    # Refresh local cache after update
    sheet_data = data_manager.get_googlesheet_data()
else:
    print("All IATA codes present.")

# ========= Search flights  =========
ORIGIN_CITY_IATA = "LON"
tomorrow = datetime.now() + timedelta(days=1)
six_month_from_today = datetime.now() + timedelta(days=(6 * 30))

for destination in sheet_data:
    city = destination["city"]
    dest_code = destination.get("iataCode", "")
    if not dest_code or dest_code == "N/A":
        print(f"{city}: N/A (no destination code)")
        continue

    print(f"Getting flights for {city}...")
    flights_json = flight_search.check_flights(
        origin_city_code=ORIGIN_CITY_IATA,
        destination_city_code=dest_code,
        from_time=tomorrow,
        to_time=six_month_from_today
    )

    cheapest = find_cheapest_flight(flights_json)
    if cheapest.price == "N/A":
        print(f"{city}: N/A")
    else:
        print(f"{city}: £{cheapest.price}")

    # Gentle pacing to reduce rate-limit risk
    time.sleep(1.5)
