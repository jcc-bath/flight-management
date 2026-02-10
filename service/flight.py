from repository.flight import FlightRepository
from repository.pilot import PilotRepository
from service.airport import LocationService
from model.flight import Flight, FlightDashboard
from model.flight import Status
from utils.datetime_utils import (
    convert_to_utc,
    str_to_datetime,
    convert_to_local_time,
    display_format,
)
from datetime import datetime, timedelta

from utils.query_builder import query_editor


class FlightService:
    def __init__(
        self,
        flightRepo: FlightRepository,
        ls: LocationService,
        pilotRepo: PilotRepository,
    ):
        self.flightRepo = flightRepo
        self.locationService = ls
        self.pilotRepo = pilotRepo

    def is_departure_valid(
        self,
        origin_id: str,
        destination_id: str,
        departure_time: datetime,
        arrival_time: datetime,
    ):
        adjusted_departure, adjusted_arrival = self.convert_times_to_utc(
            origin_id, destination_id, departure_time, arrival_time
        )

        return self.converted_depature_check(adjusted_departure, adjusted_arrival)

    def converted_depature_check(
        self, adjusted_departure_time: datetime, adjusted_arrival_time: datetime
    ):
        if adjusted_departure_time < adjusted_arrival_time:
            return True
        else:
            return False

    def convert_times_to_utc(
        self,
        origin_id: str,
        destination_id: str,
        departure_time: datetime,
        arrival_time: datetime,
    ):
        origin_timezone = self.locationService.find_location_timezone_adjustment(
            origin_id
        )
        destination_timezone = self.locationService.find_location_timezone_adjustment(
            destination_id
        )

        adjusted_departure_time = convert_to_utc(departure_time, origin_timezone)
        adjusted_arrival_time = convert_to_utc(arrival_time, destination_timezone)

        return adjusted_departure_time, adjusted_arrival_time

    def is_airport_code_valid(self, code: str):
        if len(code) == 3:
            result = self.locationService.find_location(code)
            if result is None:
                raise Exception("IATA airport code not found")
        else:
            raise Exception("IATA airport code must be three letters")

    def calculate_arrival_time(
        self,
        origin_id: str,
        location_id: str,
        departure_time: datetime,
        duration_minutes: int,
    ) -> datetime:

        origin_tz = self.locationService.find_location_timezone_adjustment(origin_id)
        dest_tz = self.locationService.find_location_timezone_adjustment(location_id)

        departure_utc = convert_to_utc(departure_time, origin_tz)
        arrival_utc = departure_utc + timedelta(minutes=duration_minutes)
        arrival_local = convert_to_local_time(arrival_utc, dest_tz)

        return arrival_local

    def custom_sql(self, sql, params) -> list[Flight]:
        flights = self.flightRepo.custom_sql(sql, params)
        results: list[Flight] = []

        for flight in flights:
            origin_tz = self.locationService.find_location_timezone_adjustment(
                flight.origin_id
            )
            dest_tz = self.locationService.find_location_timezone_adjustment(
                flight.destination_id
            )

            departure_local = convert_to_local_time(flight.departure_time, origin_tz)
            arrival_local = convert_to_local_time(flight.arrival_time, dest_tz)

            results.append(
                Flight(
                    flight.id,
                    departure_local.strftime("%Y-%m-%d %H:%M"),
                    arrival_local.strftime("%Y-%m-%d %H:%M"),
                    flight.origin_id,
                    flight.destination_id,
                    flight.status,
                    flight.call_sign,
                )
            )

        return results

    def view_all_flights(self) -> list[FlightDashboard]:
        result = self.flightRepo.view()
        results: list[FlightDashboard] = []

        for row in result:
            departure_local = convert_to_local_time(
                row.departure_time, row.departure_tz
            )
            arrival_local = convert_to_local_time(row.arrival_time, row.arrival_tz)

            results.append(
                FlightDashboard(
                    row.id,
                    departure_local.strftime("%Y-%m-%d %H:%M"),
                    arrival_local.strftime("%Y-%m-%d %H:%M"),
                    row.origin_id,
                    row.destination_id,
                    row.status,
                    row.call_sign,
                    row.pilot,
                )
            )

        return results

    def find_flight(self, flight_id: str) -> FlightDashboard | None:
        result = self.flightRepo.find(flight_id)
        if not result:
            return None
        else:
            departure_local = convert_to_local_time(
                result.departure_time, result.departure_tz
            )
            arrival_local = convert_to_local_time(
                result.arrival_time, result.arrival_tz
            )

            return FlightDashboard(
                result.id,
                departure_local.strftime("%Y-%m-%d %H:%M"),
                arrival_local.strftime("%Y-%m-%d %H:%M"),
                result.origin_id,
                result.destination_id,
                result.status,
                result.call_sign,
                result.pilot,
            )

    def delete_flight(self, flight_id: str):
        self.flightRepo.delete(flight_id)

    def validate_airport_code(self, code: str, label: str = "Airport") -> str:
        if not code or not code.strip():
            raise Exception(f"{label} code cannot be empty")

        code = code.strip().upper()

        if len(code) != 3:
            raise Exception("IATA airport code must be three letters")

        result = self.locationService.find_location(code)
        if result is None:
            raise Exception(f"{label} code '{code}' does not exist")

        return code

    def validate_origin_destination_pair(self, origin: str, destination: str) -> None:
        if origin == destination:
            raise Exception("Destination and origin cannot be the same")

    def validate_departure_time(
        self, departure_str: str, origin: str = "", allow_past: bool = False
    ) -> datetime:
        if not departure_str or not departure_str.strip():
            raise Exception("Departure time cannot be empty")

        try:
            dt = str_to_datetime(departure_str.strip())
        except:
            raise Exception(f"Invalid format. Use {display_format}")

        if not allow_past and dt < datetime.now():
            raise Exception("Departure time cannot be in the past")

        return dt

    def validate_arrival_time(
        self, arrival_str: str, destination: str = ""
    ) -> datetime:
        if not arrival_str or not arrival_str.strip():
            raise Exception("Arrival time cannot be empty")

        try:
            dt = str_to_datetime(arrival_str.strip())
        except:
            raise Exception(f"Invalid format. Use {display_format}")

        return dt

    def validate_duration(self, duration_str: str) -> int:
        try:
            duration = int(duration_str)
        except Exception:
            raise Exception("Duration must be a number")

        if duration <= 0:
            raise Exception("Duration must be greater than 0")

        if duration > 1440:  # 24 hours
            raise Exception("Duration cannot exceed 24 hours (1440 minutes)")

        return duration

    def validate_status(self, status_str: str) -> str:
        if not status_str or not status_str.strip():
            raise Exception("Status cannot be empty")

        status = status_str.strip().upper()

        if status not in Status.all():
            raise Exception(f"Status must be one of: {Status.as_string()}")

        return status

    def validate_flight_times(
        self,
        origin: str,
        destination: str,
        departure_local: datetime,
        arrival_local: datetime,
    ) -> tuple[datetime, datetime]:
        departure_utc, arrival_utc = self.convert_times_to_utc(
            origin, destination, departure_local, arrival_local
        )

        if not self.converted_depature_check(departure_utc, arrival_utc):
            raise Exception(
                f"Arrival time must be after departure time. "
                f"After timezone conversion: departure is {departure_utc.strftime('%Y-%m-%d %H:%M')}, "
                f"arrival is {arrival_utc.strftime('%Y-%m-%d %H:%M')}"
            )

        return (departure_utc, arrival_utc)

    def validate_pilot_availability(self, origin: str, departure_local: datetime):

        origin_timezone = self.locationService.find_location_timezone_adjustment(origin)
        departure_utc = convert_to_utc(departure_local, origin_timezone)
        departure_utc_str = departure_utc.strftime("%Y-%m-%d %H:%M:%S")

        available_pilots = self.pilotRepo.check_available_pilots(
            origin, departure_utc_str
        )

        if not available_pilots or len(available_pilots) == 0:
            raise Exception(
                f"No pilots are available at {origin} for departure at {departure_local.strftime('%Y-%m-%d %H:%M')}. "
                f"Please choose a different origin airport or departure time, or add a pilot to {origin}."
            )

    def update_flight_times(
        self,
        flight_id: int,
        origin: str,
        destination: str,
        departure_local: datetime,
        arrival_local: datetime,
    ) -> None:

        departure_utc, arrival_utc = self.validate_flight_times(
            origin, destination, departure_local, arrival_local
        )

        search = {"id": flight_id}
        updates = {
            "departure": departure_utc,
            "arrival": arrival_utc,
        }

        sql, params = query_editor(search, updates, "flight")
        self.custom_sql(sql, params)

    def update_flight_details(self, flight_id: int, updates_dict: dict) -> None:

        if not updates_dict:
            raise Exception("No fields to update")

        search = {"id": flight_id}

        sql, params = query_editor(search, updates_dict, "flight")
        self.custom_sql(sql, params)

    def create_flight(
        self,
        origin: str,
        destination: str,
        departure: datetime,
        duration: int,
        call_sign: str,
    ) -> tuple[str, datetime]:

        arrival = self.calculate_arrival_time(origin, destination, departure, duration)

        departure_utc, arrival_utc = self.validate_flight_times(
            origin, destination, departure, arrival
        )

        flight = Flight()
        flight.set_origin_id(origin)
        flight.set_destination_id(destination)
        flight.set_departure_time(departure_utc)
        flight.set_arrival_time(arrival_utc)
        flight.set_status(Status.SCHEDULED)
        flight.set_call_sign(call_sign)

        flight_id = self.flightRepo.insert(flight)
        return (flight_id, arrival)

    def get_departures_by_airport_and_date_range(
        self, airport_code: str, start_date: str, end_date: str
    ) -> list[FlightDashboard]:
        result = self.flightRepo.find_departures_by_airport_and_date_range(
            airport_code, start_date, end_date
        )
        results: list[FlightDashboard] = []

        for row in result:
            departure_local = convert_to_local_time(
                row.departure_time, row.departure_tz
            )
            arrival_local = convert_to_local_time(row.arrival_time, row.arrival_tz)

            results.append(
                FlightDashboard(
                    row.id,
                    departure_local.strftime("%Y-%m-%d %H:%M"),
                    arrival_local.strftime("%Y-%m-%d %H:%M"),
                    row.origin_id,
                    row.destination_id,
                    row.status,
                    row.call_sign,
                    row.pilot,
                )
            )

        return results

    def get_arrivals_by_airport_and_date_range(
        self, airport_code: str, start_date: str, end_date: str
    ) -> list[FlightDashboard]:
        result = self.flightRepo.find_arrivals_by_airport_and_date_range(
            airport_code, start_date, end_date
        )
        results: list[FlightDashboard] = []

        for row in result:
            departure_local = convert_to_local_time(
                row.departure_time, row.departure_tz
            )
            arrival_local = convert_to_local_time(row.arrival_time, row.arrival_tz)

            results.append(
                FlightDashboard(
                    row.id,
                    departure_local.strftime("%Y-%m-%d %H:%M"),
                    arrival_local.strftime("%Y-%m-%d %H:%M"),
                    row.origin_id,
                    row.destination_id,
                    row.status,
                    row.call_sign,
                    row.pilot,
                )
            )

        return results
