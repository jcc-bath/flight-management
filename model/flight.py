from datetime import datetime


class Status:
    SCHEDULED = "SCHEDULED"
    BOARDING = "BOARDING"
    CANCELLED = "CANCELLED"
    DEPARTED = "DEPARTED"
    ARRIVED = "ARRIVED"

    @staticmethod
    def all() -> list[str]:
        return [
            Status.SCHEDULED,
            Status.BOARDING,
            Status.CANCELLED,
            Status.DEPARTED,
            Status.ARRIVED,
        ]

    @staticmethod
    def as_string() -> str:
        return ", ".join(Status.all())

    @staticmethod
    def check_flight_status(choice: str) -> bool | str:
        if choice in Status.all():
            return True
        return f"Flight status must be one of: {Status.as_string()}"


class Flight:
    id: str
    departure_time: datetime
    arrival_time: datetime
    status: str
    origin_id: str
    destination_id: str
    call_sign: str

    def __init__(
        self,
        id=None,
        departure_time=None,
        arrival_time=None,
        origin_id=None,
        destination_id=None,
        status=Status.SCHEDULED,
        call_sign=None,
    ):
        self.id = id
        self.departure_time = departure_time
        self.arrival_time = arrival_time
        self.status = status
        self.origin_id = origin_id
        self.destination_id = destination_id
        self.call_sign = call_sign

    @staticmethod
    def display():
        return [
            "ID",
            "Departure",
            "Arrival",
            "Status",
            "Origin ID",
            "Destination ID",
            "Call Sign",
        ]

    def to_dict(self):
        return {
            "ID": self.id,
            "Departure": self.departure_time,
            "Arrival": self.arrival_time,
            "Status": self.status,
            "Origin ID": self.origin_id,
            "Destination ID": self.destination_id,
            "Call Sign": self.call_sign,
        }

    def set_id(self, id: str):
        self.id = id

    def set_departure_time(self, departure_time: datetime):
        self.departure_time = departure_time

    def set_arrival_time(self, arrival_time: datetime):
        self.arrival_time = arrival_time

    def set_status(self, status: str):
        self.status = status

    def set_origin_id(self, origin_id: str):
        self.origin_id = origin_id

    def set_destination_id(self, destination_id: str):
        self.destination_id = destination_id

    def set_call_sign(self, call_sign: str):
        self.call_sign = call_sign


class FlightViewDto:
    id: str
    departure_time: datetime
    departure_tz: str
    arrival_time: datetime
    arrival_tz: str
    origin_id: str
    destination_id: str
    status: str
    call_sign: str
    pilot: str

    def __init__(
        self,
        id=None,
        departure_time=None,
        departure_tz=None,
        arrival_time=None,
        arrival_tz=None,
        origin_id=None,
        destination_id=None,
        status=Status.SCHEDULED,
        call_sign=None,
        pilot=None,
    ):
        self.id = id
        self.departure_time = departure_time
        self.departure_tz = departure_tz
        self.arrival_time = arrival_time
        self.arrival_tz = arrival_tz
        self.origin_id = origin_id
        self.destination_id = destination_id
        self.status = status
        self.call_sign = call_sign
        self.pilot = pilot


class FlightDashboard:
    id: str
    departure_time: datetime
    arrival_time: datetime
    origin_id: str
    destination_id: str
    status: str
    call_sign: str
    pilot: str

    @staticmethod
    def display():
        return [
            "ID",
            "Departure",
            "Arrival",
            "Origin ID",
            "Destination ID",
            "Status",
            "Call Sign",
            "Pilot",
        ]

    def __init__(
        self,
        id=None,
        departure_time=None,
        arrival_time=None,
        origin_id=None,
        destination_id=None,
        status=Status.SCHEDULED,
        call_sign=None,
        pilot=None,
    ):
        self.id = id
        self.departure_time = departure_time
        self.arrival_time = arrival_time
        self.origin_id = origin_id
        self.destination_id = destination_id
        self.status = status
        self.call_sign = call_sign
        self.pilot = pilot

    def to_dict(self):
        return {
            "ID": self.id,
            "Departure": self.departure_time,
            "Arrival": self.arrival_time,
            "Origin ID": self.origin_id,
            "Destination ID": self.destination_id,
            "Status": self.status,
            "Call Sign": self.call_sign,
            "Pilot": self.pilot,
        }
