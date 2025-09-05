# flight_search.py
import requests
from datetime import datetime as dt, timedelta

class FlightSearch:
    #This class is responsible for talking to the Flight Search API.
    def __init__(self, endpoint, access_token, cities=None, sheet_data=None, flight_search_endpoint=None):
        self.cities = cities
        self.get_city_details_endpoint = f"{endpoint}/reference-data/locations/cities"
        self.access_token = access_token
        self.city_header = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        self.iataCodes = []
        self.city_details = []

        # Config for flight search functionalities:
        self.google_sheet_data = sheet_data
        self.flight_search_endpoint = flight_search_endpoint
        self.search_flight_details_endpoint = f"{flight_search_endpoint}/shopping/flight-offers"
        self.origin_flight_code = "LON"
        self.adult = 1
        self.non_stop = "true"
        self.currency_code = "GBP"
        self.departure_date = dt.now() + timedelta(days=1)
        self.return_date = dt.now() + timedelta(days=(6*30))

    def get_city_data(self):
        for city in (self.cities or []):
            city_params = {
                "keyword": city,
                "max": 1
            }
            get_city_details_request = requests.get(
                url=self.get_city_details_endpoint,
                params=city_params,
                headers=self.city_header,
                timeout=30
            )
            self.city_details.append(get_city_details_request.json())
        return self.city_details

    def get_iata_codes(self):
        city_data = self.get_city_data()
        for data in city_data:
            self.iataCodes.append(data["data"][0]["iataCode"])
        print(self.iataCodes)
        return self.iataCodes

    def search_flights(self):
        flight_request_data = []
        for data in (self.google_sheet_data or []):
            flight_query = {
                "originLocationCode": self.origin_flight_code,
                "destinationLocationCode": data["iataCode"],
                "departureDate": self.departure_date.strftime("%Y-%m-%d"),
                "returnDate": self.return_date.strftime("%Y-%m-%d"),
                "adults": self.adult,
                "nonStop": self.non_stop,
                "currencyCode": self.currency_code,
                "max": 5
            }
            flight_search_request = requests.get(
                url=self.search_flight_details_endpoint,
                params=flight_query,
                headers=self.city_header,
                timeout=30
            )
            flight_search_request.raise_for_status()
            flight_request_data.append(flight_search_request.json())
        return flight_request_data

    def get_destination_code(self, city_name):
        """
        Look up IATA code for a single city
        """
        headers = {"Authorization": f"Bearer {self.access_token}"}
        query = {
            "keyword": city_name,
            "max": "1",
            "include": "AIRPORTS",
        }
        resp = requests.get(
            url=self.get_city_details_endpoint,
            headers=headers,
            params=query,
            timeout=30
        )
        try:
            return resp.json()["data"][0]["iataCode"]
        except (IndexError, KeyError, ValueError):
            print(f"No airport code found for {city_name}. Response: {resp.text}")
            return "N/A"

    def check_flights(self, origin_city_code, destination_city_code, from_time, to_time):
        """
        Query Amadeus for one origin→destination range (returns raw JSON like tutor's check_flights).
        """
        headers = {"Authorization": f"Bearer {self.access_token}"}
        query = {
            "originLocationCode": origin_city_code,
            "destinationLocationCode": destination_city_code,
            "departureDate": from_time.strftime("%Y-%m-%d"),
            "returnDate": to_time.strftime("%Y-%m-%d"),
            "adults": 1,
            "nonStop": "true",
            "currencyCode": "GBP",
            "max": "10",
        }

        resp = requests.get(
            url=self.search_flight_details_endpoint,
            headers=headers,
            params=query,
            timeout=30
        )

        return resp.json()
