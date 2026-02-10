from service.flight import FlightService
from model.flight import FlightDashboard
from utils.result_formatter import result_formatter


class OverviewUI:
    def __init__(self, flight_service: FlightService):
        self.flight_service = flight_service

    def overview_menu(self):
        print("\n")
        print("1. View Departures")
        print("2. View Arrivals")
        print("0. Main Menu\n")

    def overview_flow(self):
        self.overview_menu()
        selection = input()

        match selection:
            case "1":
                self.view_departures()
                self.overview_flow()
            case "2":
                self.view_arrivals()
                self.overview_flow()
            case "0":
                return
            case _:
                print("Invalid Choice")
                self.overview_flow()

    def view_departures(self):
        airport_code = self._get_airport_code()
        if airport_code is None:
            return

        start_date, end_date = self._get_date_range()
        if start_date is None or end_date is None:
            return

        try:
            flights = self.flight_service.get_departures_by_airport_and_date_range(
                airport_code, start_date, end_date
            )
            if flights and len(flights) > 0:
                print(
                    f"\n=== Departures from {airport_code} ({start_date} to {end_date}) ===\n"
                )
                self._print_flights(flights)
            else:
                print(
                    f"\nNo departures found from {airport_code} between {start_date} and {end_date}"
                )
        except Exception as e:
            print(f"Error retrieving departures: {e}")

    def view_arrivals(self):
        airport_code = self._get_airport_code()
        if airport_code is None:
            return

        start_date, end_date = self._get_date_range()
        if start_date is None or end_date is None:
            return

        try:
            flights = self.flight_service.get_arrivals_by_airport_and_date_range(
                airport_code, start_date, end_date
            )
            if flights and len(flights) > 0:
                print(
                    f"\n=== Arrivals to {airport_code} ({start_date} to {end_date}) ===\n"
                )
                self._print_flights(flights)
            else:
                print(
                    f"\nNo arrivals found to {airport_code} between {start_date} and {end_date}"
                )
        except Exception as e:
            print(f"Error retrieving arrivals: {e}")

    def _get_airport_code(self) -> str | None:
        while True:
            airport_input = input("Enter airport code: ").strip()
            try:
                airport_code = self.flight_service.validate_airport_code(
                    airport_input, "Airport"
                )
                return airport_code
            except Exception as e:
                print(str(e))
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return None

    def _get_date_range(self) -> tuple[str | None, str | None]:
        while True:
            start_date_input = input("Enter start date (YYYY-MM-DD): ").strip()
            if not self._validate_date_format(start_date_input):
                print("Invalid date format. Please use YYYY-MM-DD")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return None, None
                continue

            end_date_input = input("Enter end date (YYYY-MM-DD): ").strip()
            if not self._validate_date_format(end_date_input):
                print("Invalid date format. Please use YYYY-MM-DD")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return None, None
                continue

            if start_date_input > end_date_input:
                print("Start date must be before or equal to end date")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return None, None
                continue

            return start_date_input, end_date_input

    def _validate_date_format(self, date_str: str) -> bool:
        if len(date_str) != 10:
            return False
        parts = date_str.split("-")
        if len(parts) != 3:
            return False
        try:
            year = int(parts[0])
            month = int(parts[1])
            day = int(parts[2])
            if year < 1900 or year > 9999:
                return False
            if month < 1 or month > 12:
                return False
            if day < 1 or day > 31:
                return False
            return True
        except ValueError:
            return False

    def _print_flights(self, flights: list[FlightDashboard]):
        rows = [f.to_dict() for f in flights]
        result_formatter(
            FlightDashboard.display(),
            rows,
        )
