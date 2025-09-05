import requests
from pprint import pprint

class DataManager:
    #This class is responsible for talking to the Google Sheet.
    def __init__(self, endpoint, auth):
        self.sheety_endpoint = endpoint
        self.sheety_auth = auth

        self.sheety_header = {
            "Content-Type": "application/json",
            "Authorization": self.sheety_auth
        }

        self.sheet_data = []

    def get_googlesheet_data(self):
        get_data_request = requests.get(url=self.sheety_endpoint, headers=self.sheety_header)
        # print(get_data_request.json())
        data = get_data_request.json()
        self.sheet_data = data["prices"]
        # pprint(self.sheet_data)
        return self.sheet_data

    def get_city_names(self):
        if not self.sheet_data:
            self.get_googlesheet_data()
        return [rows["city"] for rows in self.sheet_data]

    def insert_iata_codes(self, iata_codes):
        obj_id = 1
        for code in iata_codes:
            obj_id += 1
            sheety_payload = {
                "price": {
                    "iataCode": code
                }
            }

            requests.put(url=f"{self.sheety_endpoint}/{obj_id}", json=sheety_payload, headers=self.sheety_header)