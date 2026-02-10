from repository.passenger import PassengerRepository
from repository.flight import FlightRepository
from model.passenger import Passenger, PassengerManifest
import re


class PassengerService:
    def __init__(
        self, passengerRepo: PassengerRepository, flightRepo: FlightRepository
    ) -> None:
        self.passengerRepo = passengerRepo
        self.flightRepo = flightRepo

    def validate_passport_number(self, passport_number: str) -> str:
        if not passport_number or not passport_number.strip():
            raise Exception("Passport number cannot be empty")

        passport = passport_number.strip().upper()

        if not passport.isalnum():
            raise Exception("Passport number must be alphanumeric")

        if len(passport) < 4 or len(passport) > 15:
            raise Exception("Passport number must be between 4 and 15 characters")

        return passport

    def validate_first_name(self, first_name: str) -> str:
        if not first_name or not first_name.strip():
            raise Exception("First name cannot be empty")

        return first_name.strip()

    def validate_last_name(self, last_name: str) -> str:
        if not last_name or not last_name.strip():
            raise Exception("Last name cannot be empty")

        return last_name.strip()

    def validate_nationality(self, nationality: str) -> str:
        if not nationality or not nationality.strip():
            raise Exception("Nationality cannot be empty")

        return nationality.strip()

    def validate_phone_number(self, phone_number: str) -> str:
        if not phone_number or not phone_number.strip():
            raise Exception("Phone number cannot be empty")

        phone = phone_number.strip()

        if not any(c.isdigit() for c in phone):
            raise Exception("Phone number must contain digits")

        return phone

    def validate_seat_number(self, seat_number: str, flight_id: str) -> str:
        if not seat_number or not seat_number.strip():
            raise Exception("Seat number cannot be empty")

        seat = seat_number.strip().upper()

        if not re.match(r"^\d{1,3}[A-Z]$", seat):
            raise Exception("Seat number must be in format like '12A' or '1B'")

        passengers = self.passengerRepo.view_passengers_on_flight(flight_id)
        taken_seats = [p.seat_number for p in passengers]

        if seat in taken_seats:
            raise Exception(f"Seat {seat} is already taken on this flight")

        return seat

    def validate_flight_capacity(self, flight_id: str) -> None:
        if not self.flightRepo.has_capacity(flight_id):
            current = self.flightRepo.count_passengers(flight_id)
            capacity = self.flightRepo.get_capacity(flight_id)
            raise Exception(
                f"Flight is at full capacity ({current}/{capacity}). Cannot add more passengers."
            )

    def add_passenger_to_flight(
        self,
        flight_id: str,
        passport_number: str,
        first_name: str,
        last_name: str,
        nationality: str,
        phone_number: str,
        seat_number: str,
    ) -> Passenger:
        self.validate_flight_capacity(flight_id)

        validated_passport = self.validate_passport_number(passport_number)
        validated_first_name = self.validate_first_name(first_name)
        validated_last_name = self.validate_last_name(last_name)
        validated_nationality = self.validate_nationality(nationality)
        validated_phone = self.validate_phone_number(phone_number)
        validated_seat = self.validate_seat_number(seat_number, flight_id)

        passenger = Passenger(
            validated_passport,
            validated_first_name,
            validated_last_name,
            validated_nationality,
            validated_phone,
        )

        self.passengerRepo.insert(passenger, flight_id, validated_seat)
        return passenger

    def view_passengers_on_flight(self, flight_id: str) -> list[PassengerManifest]:
        return self.passengerRepo.view_passengers_on_flight(flight_id)

    def remove_from_flight(self, flight_id: str, passport_number: str):
        self.passengerRepo.remove_from_flight(flight_id, passport_number)
