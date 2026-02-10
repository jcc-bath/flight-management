from model.flight import Flight, FlightDashboard, Status
from service.plane import PlaneService
from service.flight import FlightService
from ui.passenger import PassengerUI
from utils.datetime_utils import convert_date
from utils.query_builder import query_builder
from utils.result_formatter import result_formatter
from utils.datetime_utils import display_format
import datetime


class FlightUI:
    def __init__(
        self,
        flight_service: FlightService,
        plane_service: PlaneService,
        passenger_ui: PassengerUI,
    ):
        self.flight_service = flight_service
        self.plane_service = plane_service
        self.passenger_ui = passenger_ui

    def flight_menu(self):
        print("\n")
        print("1. View all flights")
        print("2. Add flight")
        print("3. Search flights")
        print("4. Edit flight")
        print("5. Delete flight")
        print("0. Main menu\n")

    # Entry point to the flight menu called from main.py. Functions are largely self descriptive. View all flights, add a new flight, filter existing flights, edit an existing flight, delete an existing flight.
    def flight_flow(self):
        self.flight_menu()
        selection = input()

        match selection:
            case "1":
                self.view_all()
                self.flight_flow()
            case "2":
                self.add()
                self.flight_flow()
            case "3":
                self.find_filter()
                self.flight_flow()
            case "4":
                self.edit_flow()
                self.flight_flow()
            case "5":
                self.delete_flight()
                self.flight_flow()
            case "0":
                return
            case _:
                print("\nInvalid Choice")

    def view_all(self):
        flights = self.flight_service.view_all_flights()
        self.print_flight_dashboard(flights)

    # Like all add/create flows, we validate each input against any service rules, gather all valid inputs and then pass to the service layer to create the new record.
    # The user is given the option to retry or cancel if any input is invalid.
    # Here we auto assign a pilot to the flight if one is available at the origin airport and show the user the available planes to assign to the flight.
    def add(self):

        while True:
            origin_input = input("Enter origin airport code: ").strip()
            try:
                origin = self.flight_service.validate_airport_code(
                    origin_input, "Origin"
                )
                break
            except Exception as e:
                print(str(e))
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return

        while True:
            destination_input = input("Enter destination airport code: ").strip()
            try:
                destination = self.flight_service.validate_airport_code(
                    destination_input, "Destination"
                )

                self.flight_service.validate_origin_destination_pair(
                    origin, destination
                )
                break
            except Exception as e:
                print(str(e))
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return

        while True:
            print(f"\nEnter departure time in format {display_format}:")
            departure_input = input("Departure time (local at origin): ").strip()
            try:
                departure = self.flight_service.validate_departure_time(
                    departure_input, origin
                )
                break
            except Exception as e:
                print(str(e))
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return

        print("\nChecking pilot availability...")

        try:
            self.flight_service.validate_pilot_availability(origin, departure)
            print("\nPilot can be assigned!")
        except Exception as e:
            print(f"\n{str(e)}")
            retry = (
                input(
                    "\nWould you like to restart and choose a different origin or departure time? (yes/no): "
                )
                .strip()
                .lower()
            )
            if retry == "yes":
                return self.add()
            else:
                print("Flight creation cancelled.")
                return

        while True:
            duration_input = input("Enter flight duration in minutes: ").strip()
            try:
                duration = self.flight_service.validate_duration(duration_input)
                break
            except Exception as e:
                print(str(e))
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return

        planes = self.plane_service.available_planes(origin, departure)

        if not planes or len(planes) == 0:
            print("\nNo planes available for this flight!")
            return

        print("\n=== Available Planes ===\n")
        result_formatter(
            ["Call Sign", "Model", "Capacity", "Airport"],
            [p.to_dict() for p in planes],
        )

        while True:
            call_sign_input = input("\nEnter plane call sign (or 'cancel'): ").strip()

            if call_sign_input.lower() == "cancel":
                print("Flight creation cancelled.")
                return

            available_call_signs = [plane.call_sign for plane in planes]
            if call_sign_input.upper() not in available_call_signs:
                print(
                    f"Error: '{call_sign_input}' is not in the list of available planes."
                )
                continue

            call_sign = call_sign_input.upper()
            break

        try:
            # Here we create the flight and the pilot is auto assigned via trigger
            flight_id, arrival = self.flight_service.create_flight(
                origin, destination, departure, duration, call_sign
            )
            print(f"\nFlight created successfully! (ID: {flight_id})")
            if arrival:
                print(f"Arrival time: {arrival.strftime('%Y-%m-%d %H:%M')}")
        except Exception as e:
            print(f"\nError creating flight: {str(e)}")

    def get_valid_duration(self) -> int:
        try:
            print("Please enter flight duration in minutes")
            duration = int(input())
            if duration <= 0:
                print("Flight duration must be greater than 0")
                return self.get_valid_duration()
            return duration
        except Exception:
            print("Error: Please enter a valid number")
            return self.get_valid_duration()

    def get_valid_datetime(self, label: str):
        dt = convert_date(label)

        if dt < datetime.datetime.now():
            print(f"{label.title()} cannot be in the past")
            return self.get_valid_datetime(label)

        return dt

    def find_filter(self):
        self.build_params()

    def build_params(self):
        flight_filters = self.collect_filters()

        # User cancelled the search
        if flight_filters is None:
            print("Search cancelled.")
            return

        sql, params = query_builder(flight_filters, "flight")
        flights = self.flight_service.custom_sql(sql, params)

        self.print_flights(flights)

        if input("\nContinue searching? Y/N: ").strip().upper() == "Y":
            self.build_params()

    def _get_validated_input(
        self, prompt: str, validator_func=None, allow_empty: bool = True
    ):
        while True:
            user_input = input(prompt).strip()

            # Allow empty input
            if not user_input and allow_empty:
                return ""

            # If no validator, return
            if validator_func is None:
                return user_input

            # Try validation
            try:
                return validator_func(user_input)
            except Exception as e:
                print(str(e))
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    return None

    def collect_filters(self):

        # Collect filters from user input, validate and build a dictionary of filters to pass to the service layer to execute custom but bound SQL.

        print("\n=== Search Flights ===")
        print("Press Enter to skip any filter\n")

        filters = {}

        id_input = self._get_validated_input("Flight ID: ")
        if id_input is None:
            return None
        if id_input:
            filters["id"] = id_input

        status_input = self._get_validated_input(
            f"Status ({Status.as_string()}): ",
            lambda s: self.flight_service.validate_status(s) if s else "",
        )
        if status_input is None:
            return None
        if status_input:
            filters["status"] = status_input

        origin_input = self._get_validated_input(
            "Origin airport code: ",
            lambda s: (
                self.flight_service.validate_airport_code(s, "Origin") if s else ""
            ),
        )
        if origin_input is None:
            return None
        if origin_input:
            filters["origin_id"] = origin_input

        destination_input = self._get_validated_input(
            "Destination airport code: ",
            lambda s: (
                self.flight_service.validate_airport_code(s, "Destination") if s else ""
            ),
        )
        if destination_input is None:
            return None
        if destination_input:
            filters["destination_id"] = destination_input

        call_sign_input = self._get_validated_input("Call sign: ")
        if call_sign_input is None:
            return None
        if call_sign_input:
            filters["call_sign"] = call_sign_input.upper()

        return filters

    def print_flights(self, flights: list[Flight]):
        if flights:
            rows = [f.to_dict() for f in flights]
            result_formatter(
                Flight.display(),
                rows,
            )
        else:
            print("\n No flights found!")

    def print_flight_dashboard(self, flights: list[FlightDashboard]):
        if flights:
            rows = [f.to_dict() for f in flights]
            result_formatter(
                FlightDashboard.display(),
                rows,
            )
        else:
            print("\n No flights found!")

    def refresh_flight_data(self, flight_id: str):
        flight = self.flight_service.find_flight(flight_id)
        if flight:
            self.print_flight_dashboard([flight])
        else:
            print("\nFlight not found!")

    def edit_flow(self):

        flight_id = input("Enter flight ID to change flight details: ")

        # Get flight data and filter to requested
        flight = self.flight_service.find_flight(flight_id)
        if not flight:
            print("\nFlight not found!")
            return

        self.print_flight_dashboard([flight])

        while True:
            print("\n1. Change flight details")
            print("2. Edit flight times")
            print("3. View passenger information")
            print("4. Back")
            selection = input()

            match selection:
                case "1":
                    self.edit_flight_details(flight_id, flight)
                    self.refresh_flight_data(flight_id)
                case "2":
                    self.edit_flight_times(flight_id, flight)

                case "3":
                    # Directly use flight_id for passenger management
                    self.passenger_ui.passenger_flow(flight_id)
                case "4":
                    return
                case _:
                    print("\nInvalid Choice")

    def edit_flight_times(self, flight_id, current_flight: FlightDashboard):
        from utils.datetime_utils import str_to_datetime

        current_departure_str = current_flight.departure_time
        current_arrival_str = current_flight.arrival_time
        current_origin = current_flight.origin_id
        current_destination = current_flight.destination_id

        if (
            not current_origin
            or not current_destination
            or not current_departure_str
            or not current_arrival_str
        ):
            print("Error: Missing required flight data")
            return

        current_departure_local = str_to_datetime(current_departure_str)
        current_arrival_local = str_to_datetime(current_arrival_str)

        print("\n=== Edit Flight Times ===")
        print("Press Enter to keep current value, or enter new value to update\n")
        print(f"Origin: {current_origin}, Destination: {current_destination}")
        print(
            f"Current departure time (local at {current_origin}): {current_departure_str}"
        )
        print(
            f"Current arrival time (local at {current_destination}): {current_arrival_str}\n"
        )

        new_departure_local = current_departure_local

        print(
            f"Enter new departure time in format {display_format} (or press Enter to keep current):"
        )
        departure_input = input(f"Departure time (local at {current_origin}): ").strip()

        if departure_input:
            try:
                new_departure_local = self.flight_service.validate_departure_time(
                    departure_input, current_origin
                )
            except Exception as e:
                print(f"\n{str(e)}")
                return

        new_arrival_local = current_arrival_local

        print(
            f"\nEnter new arrival time in format {display_format} (or press Enter to keep current):"
        )
        arrival_input = input(
            f"Arrival time (local at {current_destination}): "
        ).strip()

        if arrival_input:
            try:
                new_arrival_local = self.flight_service.validate_arrival_time(
                    arrival_input, current_destination
                )
            except Exception as e:
                print(f"\n{str(e)}")
                return

        if not departure_input and not arrival_input:
            print("\nNo changes made.")
            return
        try:
            self.flight_service.update_flight_times(
                flight_id,
                current_origin,
                current_destination,
                new_departure_local,
                new_arrival_local,
            )
            print("\nFlight times updated successfully!")
            self.refresh_flight_data(flight_id)
        except Exception as e:
            print("Error updating flight times")
            print(f"\n{str(e)}")

    def edit_flight_details(self, flight_id, current_flight: FlightDashboard):

        updates = {}
        departure_time = current_flight.departure_time
        current_status = current_flight.status
        current_origin = current_flight.origin_id
        current_destination = current_flight.destination_id
        current_call_sign = current_flight.call_sign

        print("\n=== Edit Flight Details ===")
        print("Press Enter to keep current value, or enter new value to update\n")

        status_input = input(
            f"Flight status (current: {current_status}) - Options: {Status.as_string()}: "
        ).strip()
        if status_input:
            try:
                validated_status = self.flight_service.validate_status(status_input)
                updates["status"] = validated_status
            except Exception as e:
                print(str(e))
                return

        origin_input = input(
            f"Origin airport code (current: {current_origin}): "
        ).strip()
        origin_id = str(current_origin) if current_origin else ""

        if origin_input:
            try:
                origin_id = self.flight_service.validate_airport_code(
                    origin_input, "Origin"
                )
                updates["origin_id"] = origin_id
            except Exception as e:
                print(str(e))
                return

        destination_input = input(
            f"Destination airport code (current: {current_destination}): "
        ).strip()
        destination_id = str(current_destination) if current_destination else ""

        if destination_input:
            try:
                location_id = self.flight_service.validate_airport_code(
                    destination_input, "Destination"
                )
                updates["destination_id"] = destination_id
            except Exception as e:
                print(str(e))
                return

        if origin_input or destination_input:
            try:
                self.flight_service.validate_origin_destination_pair(
                    origin_id, location_id
                )
            except Exception as e:
                print(str(e))
                return

        call_sign_input = input(
            f"Plane call sign (current: {current_call_sign}) - Enter 'list' to see available planes: "
        ).strip()

        if call_sign_input.upper() == "LIST":
            check_origin = origin_id
            check_departure = departure_time

            available_planes = self.plane_service.available_planes(
                check_origin, check_departure
            )

            if available_planes and len(available_planes) > 0:
                print("\nAvailable Planes:")
                rows = [
                    {"Call Sign": p.call_sign, "Current Airport": p.airport}
                    for p in available_planes
                ]
                result_formatter(["Call Sign", "Current Airport"], rows)
                call_sign_input = input(
                    f"\nEnter plane call sign (current: {current_call_sign}): "
                ).strip()
            else:
                print(
                    f"\nNo planes available at {check_origin} for the specified departure time"
                )
                call_sign_input = input(
                    f"\nEnter plane call sign anyway (current: {current_call_sign}): "
                ).strip()

        if call_sign_input and call_sign_input.upper() != "LIST":
            check_origin = origin_id
            check_departure = departure_time

            available_planes = self.plane_service.available_planes(
                check_origin, check_departure
            )
            available_call_signs = (
                [plane.call_sign for plane in available_planes]
                if available_planes
                else []
            )

            if call_sign_input.upper() not in available_call_signs:
                print(
                    f"\nWarning: Plane '{call_sign_input}' may not be available at {check_origin}"
                )
                confirm = input("Assign anyway? (yes/no): ").strip().lower()
                if confirm != "yes":
                    print("Plane assignment cancelled")
                    call_sign_input = ""

            if call_sign_input:
                updates["call_sign"] = call_sign_input.upper()

        if not updates:
            print("\nNo changes made.")
            return

        try:
            self.flight_service.update_flight_details(flight_id, updates)
            print("\nFlight updated successfully!")
        except Exception as e:
            print(f"\n{str(e)}")

    def delete_flight(self):
        flights = self.flight_service.view_all_flights()

        if not flights or len(flights) == 0:
            print("\nNo flights found!")
            return

        print("\nAll Flights:")
        rows = [
            {
                "ID": f.id,
                "Origin": f.origin_id,
                "Destination": f.destination_id,
                "Departure": f.departure_time,
                "Arrival": f.arrival_time,
                "Status": f.status,
                "Plane": f.call_sign,
            }
            for f in flights
        ]
        result_formatter(
            ["ID", "Origin", "Destination", "Departure", "Arrival", "Status", "Plane"],
            rows,
        )

        flight_id = input("\nEnter the ID of the flight to delete: ").strip()

        if not flight_id:
            print("Invalid flight ID")
            return

        # Confirm deletion
        confirm = (
            input(
                f"Are you sure you want to delete flight {flight_id}? This will also delete the passenger assignments. (yes/no): "
            )
            .strip()
            .lower()
        )

        if confirm != "yes":
            print("Flight deletion cancelled")
            return

        try:
            self.flight_service.delete_flight(flight_id)
            print(f"Flight {flight_id} deleted successfully!")
        except Exception as e:
            print(f"Error deleting flight: {e}")
