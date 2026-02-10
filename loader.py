from datetime import datetime, timedelta
from service.timezone import TimezoneService
from service.airport import LocationService
from service.plane import PlaneService
from service.flight import FlightService
from service.pilot import PilotService
from service.passenger import PassengerService
from model.timezone import Timezone
from model.airport import Airport
from model.flight import Flight, Status


def seed_data(
    timezone_service: TimezoneService,
    location_service: LocationService,
    plane_service: PlaneService,
    flight_service: FlightService,
    pilot_service: PilotService,
    passenger_service: PassengerService,
    debug=True,
):
    timezones_data = [
        ("GMT", "Greenwich Mean Time", "+00:00"),
        ("EST", "Eastern Standard Time", "-05:00"),
        ("PST", "Pacific Standard Time", "-08:00"),
        ("JST", "Japan Standard Time", "+09:00"),
        ("AEST", "Australian Eastern Standard Time", "+10:00"),
    ]

    for tz_id, tz_name, utc_adjustment in timezones_data:
        timezone = Timezone()
        timezone.set_id(tz_id)
        timezone.set_name(tz_name)
        timezone.set_utc_adjustment(utc_adjustment)
        try:
            timezone_service.create_timezone(
                timezone.id, timezone.name, timezone.utc_adjustment
            )
            if debug:
                print(f"Added timezone: {tz_id} - {tz_name}")
        except Exception as e:
            if debug:
                print(f"Error adding timezone {tz_id}: {e}")

    locations_data = [
        ("LHR", "London Heathrow", "GMT"),
        ("JFK", "New York JFK", "EST"),
        ("LAX", "Los Angeles", "PST"),
        ("NRT", "Tokyo Narita", "JST"),
        ("SYD", "Sydney Airport", "AEST"),
    ]

    for dest_id, dest_name, tz in locations_data:
        airport = Airport()
        airport.set_id(dest_id)
        airport.set_name(dest_name)
        airport.set_timezone(tz)
        try:
            location_service.add_location(airport)
            if debug:
                print(f"Added airport: {dest_id} - {dest_name}")
        except Exception as e:
            if debug:
                print(f"Error adding airport {dest_id}: {e}")

    planes_data = [
        ("BA001", "Boeing 747", "400", "LHR"),
        ("BA002", "Airbus A380", "550", "LHR"),
        ("BA003", "Boeing 787", "330", "JFK"),
        ("BA004", "Airbus A350", "350", "SYD"),
        ("BA005", "Boeing 777", "380", "LHR"),
        ("BA006", "Boeing 777", "380", "LAX"),
    ]

    pilots_data = [
        ("P001", "Alice", "Jones", "British", "+44123456789", "LHR"),
        ("P002", "Bob", "Smith", "American", "+123456789", "JFK"),
        ("P003", "Charlie", "Brown", "Australian", "+61234567890", "SYD"),
        ("P004", "Diana", "Tanaka", "Japanese", "+81234567890", "NRT"),
        ("P005", "Eve", "Williams", "British", "+44987654321", "LHR"),
        ("P006", "Frank", "Garcia", "American", "+1987654321", "LAX"),
    ]

    for id, first_name, last_name, nationality, phone_number, airport in pilots_data:
        try:
            pilot_service.create_pilot(
                id, first_name, last_name, nationality, phone_number, airport
            )
            if debug:
                print(f"Added pilot: {id} - {first_name} - {nationality}")
        except Exception as e:
            if debug:
                print(f"Error adding pilot {id}: {e}")
                exit(1)

    for call_sign, model, capacity, airport in planes_data:
        try:
            plane_service.create_plane(call_sign, model, capacity, airport)
            if debug:
                print(f"Added plane: {call_sign} - {model}")
        except Exception as e:
            if debug:
                print(f"Error adding plane {call_sign}: {e}")

    base_date = datetime.now()

    flights_data = [
        ("LHR", "JFK", "BA001", 0, 8),
        ("JFK", "LHR", "BA001", 1, 9),
        ("LHR", "LAX", "BA002", 2, 13),
        ("LAX", "LHR", "BA002", 3, 14),
        ("JFK", "LAX", "BA003", 4, 10),
        ("LAX", "SYD", "BA003", 5, 18),
        ("SYD", "NRT", "BA004", 6, 12),
        ("NRT", "LAX", "BA004", 7, 14),
        ("LHR", "SYD", "BA005", 8, 22),
        ("SYD", "LHR", "BA005", 9, 23),
        ("LHR", "JFK", "BA001", 10, 8),
        ("JFK", "LHR", "BA001", 11, 9),
        ("LHR", "LAX", "BA002", 12, 13),
        ("LAX", "LHR", "BA002", 13, 14),
        ("JFK", "LAX", "BA003", 14, 10),
        ("LAX", "SYD", "BA003", 15, 18),
        ("SYD", "NRT", "BA004", 16, 12),
        ("NRT", "LAX", "BA004", 17, 14),
        ("LHR", "SYD", "BA005", 18, 22),
        ("SYD", "LHR", "BA005", 19, 23),
    ]

    flight_ids: list[int] = []

    for (
        origin_id,
        destination_id,
        plane_call_sign,
        day_offset,
        duration_hours,
    ) in flights_data:
        flight = Flight()

        # Departure time in origin's local time
        departure_local = base_date + timedelta(days=day_offset, hours=10)

        # Get timezone adjustments
        origin_tz = location_service.find_location_timezone_adjustment(origin_id)
        dest_tz = location_service.find_location_timezone_adjustment(destination_id)

        from utils.datetime_utils import convert_to_utc, convert_to_local_time

        departure_utc = convert_to_utc(departure_local, origin_tz)
        arrival_utc = departure_utc + timedelta(hours=duration_hours)
        arrival_local = convert_to_local_time(arrival_utc, dest_tz)

        flight.set_origin_id(origin_id)
        flight.set_destination_id(destination_id)
        flight.set_call_sign(plane_call_sign)
        flight.set_departure_time(departure_local)
        flight.set_arrival_time(arrival_local)
        flight.set_status(Status.SCHEDULED)

        try:
            flight_id, _ = flight_service.create_flight(
                origin_id,
                destination_id,
                departure_local,
                duration_hours,
                plane_call_sign,
            )
            if debug:
                print(
                    f"Added flight: {origin_id} -> {destination_id} on {plane_call_sign}"
                )
            flight_ids.append(int(flight_id))
        except Exception as e:
            if debug:
                print(f"Error adding flight {origin_id} -> {destination_id}: {e}")

    # Passenger data
    passengers_data = [
        ("GB123456", "John", "Smith", "British", "+447700900123"),
        ("US789012", "Sarah", "Johnson", "American", "+12025551234"),
        ("AU345678", "Michael", "Chen", "Australian", "+61412345678"),
        ("JP901234", "Yuki", "Tanaka", "Japanese", "+819012345678"),
        ("GB567890", "Emma", "Williams", "British", "+447700900456"),
        ("US234567", "David", "Martinez", "American", "+13105551234"),
        ("AU890123", "Olivia", "Brown", "Australian", "+61423456789"),
        ("JP456789", "Hiroshi", "Sato", "Japanese", "+819023456789"),
        ("GB678901", "James", "Taylor", "British", "+447700900789"),
        ("US345678", "Emily", "Davis", "American", "+14155551234"),
        ("AU012345", "Liam", "Wilson", "Australian", "+61434567890"),
        ("JP567890", "Sakura", "Yamamoto", "Japanese", "+819034567890"),
        ("GB789012", "Sophie", "Anderson", "British", "+447700901234"),
        ("US456789", "Daniel", "Garcia", "American", "+13235551234"),
        ("AU123456", "Isabella", "Moore", "Australian", "+61445678901"),
        ("JP678901", "Kenji", "Nishio", "Japanese", "+819045678901"),
        ("GB890123", "Oliver", "Thomas", "British", "+447700902345"),
        ("US567890", "Ava", "Rodriguez", "American", "+17185551234"),
        ("AU234567", "Noah", "Taylor", "Australian", "+61456789012"),
        ("JP789012", "Aiko", "Nakamura", "Japanese", "+819056789012"),
    ]

    def add_passengers_to_flight(flight_id, passengers_data):
        for (passport, first, last, nat, phone), seat in passengers_data:
            try:
                passenger_service.add_passenger_to_flight(
                    flight_id, passport, first, last, nat, phone, seat
                )
                if debug:
                    print(
                        f"Added passenger {first} {last} to flight {flight_id}, seat {seat}"
                    )
            except Exception as e:
                if debug:
                    print(f"Error adding passenger to flight {flight_id}: {e}")

    flight_1_passengers = [
        (passengers_data[0], "1A"),
        (passengers_data[1], "1B"),
        (passengers_data[2], "2A"),
        (passengers_data[3], "2B"),
        (passengers_data[4], "3A"),
    ]

    add_passengers_to_flight(str(flight_ids[0]), flight_1_passengers)

    flight_2_passengers = [
        (passengers_data[5], "1A"),
        (passengers_data[6], "1B"),
        (passengers_data[7], "2A"),
        (passengers_data[8], "2B"),
    ]
    add_passengers_to_flight(str(flight_ids[1]), flight_2_passengers)

    flight_3_passengers = [
        (passengers_data[9], "1A"),
        (passengers_data[10], "1B"),
        (passengers_data[11], "2A"),
        (passengers_data[12], "2B"),
        (passengers_data[13], "3A"),
        (passengers_data[14], "3B"),
    ]
    add_passengers_to_flight(str(flight_ids[2]), flight_3_passengers)

    flight_5_passengers = [
        (passengers_data[15], "1A"),
        (passengers_data[16], "1B"),
        (passengers_data[17], "2A"),
        (passengers_data[18], "2B"),
        (passengers_data[19], "3A"),
    ]
    add_passengers_to_flight(str(flight_ids[4]), flight_5_passengers)
