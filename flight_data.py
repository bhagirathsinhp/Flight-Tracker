# flight_data.py

class FlightData:
    def __init__(self, price, origin_airport, destination_airport, out_date, return_date):
        """
        Stores the final flight details we care about.
        """
        self.price = price
        self.origin_airport = origin_airport
        self.destination_airport = destination_airport
        self.out_date = out_date
        self.return_date = return_date


def find_cheapest_flight(data):
    """
    Given one Amadeus flight-offers response (dict), return the cheapest FlightData.
    Falls back to N/A if the response is empty or malformed.
    """
    try:
        if data is None or not data.get('data'):
            print("No flight data")
            return FlightData("N/A", "N/A", "N/A", "N/A", "N/A")

        # Seed with first flight
        first_flight = data['data'][0]
        lowest_price = float(first_flight["price"]["grandTotal"])
        origin = first_flight["itineraries"][0]["segments"][0]["departure"]["iataCode"]
        destination = first_flight["itineraries"][0]["segments"][0]["arrival"]["iataCode"]
        out_date = first_flight["itineraries"][0]["segments"][0]["departure"]["at"].split("T")[0]
        return_date = first_flight["itineraries"][1]["segments"][0]["departure"]["at"].split("T")[0]
        cheapest_flight = FlightData(lowest_price, origin, destination, out_date, return_date)

        # Scan for cheaper
        for flight in data["data"]:
            price = float(flight["price"]["grandTotal"])
            if price < lowest_price:
                lowest_price = price
                origin = flight["itineraries"][0]["segments"][0]["departure"]["iataCode"]
                destination = flight["itineraries"][0]["segments"][0]["arrival"]["iataCode"]
                out_date = flight["itineraries"][0]["segments"][0]["departure"]["at"].split("T")[0]
                return_date = flight["itineraries"][1]["segments"][0]["departure"]["at"].split("T")[0]
                cheapest_flight = FlightData(lowest_price, origin, destination, out_date, return_date)
                print(f"Lowest price to {destination} is £{lowest_price}")

        return cheapest_flight
    except Exception:
        # Any unexpected shape → safe fallback
        return FlightData("N/A", "N/A", "N/A", "N/A", "N/A")
