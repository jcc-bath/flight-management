from loader import seed_data
from repository.setup import DatabaseSetup

from repository.flight import FlightRepository
from service.flight import FlightService
from ui.flight import FlightUI
from repository.pilot import PilotRepository
from service.pilot import PilotService
from ui.pilot import PilotUI
from repository.airport import LocationRepository
from service.airport import LocationService
from ui.airport import LocationUI
from repository.timezone import TimezoneRepository
from service.timezone import TimezoneService
from ui.timezone import TimezoneUI
from repository.plane import PlaneRepository
from service.plane import PlaneService
from repository.passenger import PassengerRepository
from service.passenger import PassengerService
from ui.passenger import PassengerUI
from ui.plane import PlaneUI
from ui.overview import OverviewUI


def main() -> None:

    run_setup = False

    # Setup the initial connection for reuse across all repositories.
    # Create repositories, services and UI components and wire any dependencies together
    db_conn = DatabaseSetup(reset_database=run_setup).conn

    timezone_repository = TimezoneRepository(db_conn)
    location_repository = LocationRepository(db_conn)
    flight_repository = FlightRepository(db_conn)
    plane_repository = PlaneRepository(db_conn)
    pilot_repository = PilotRepository(db_conn)
    passenger_repository = PassengerRepository(db_conn)

    # Create views after all tables have been initialized
    flight_repository.create_views()

    passenger_service = PassengerService(passenger_repository, flight_repository)
    passenger_ui = PassengerUI(passenger_service)

    timezone_service = TimezoneService(timezone_repository)
    timezone_ui = TimezoneUI(timezone_service)
    location_service = LocationService(location_repository, timezone_service)
    location_ui = LocationUI(location_service)
    plane_service = PlaneService(plane_repository, location_service)
    plane_ui = PlaneUI(plane_service)

    flight_service = FlightService(
        flight_repository, location_service, pilot_repository
    )
    flight_ui = FlightUI(flight_service, plane_service, passenger_ui=passenger_ui)
    pilot_service = PilotService(pilot_repository, location_service)
    pilot_ui = PilotUI(pilot_service)
    overview_ui = OverviewUI(flight_service)

    # Seed the database with initial data if needed for development mode
    if run_setup:
        seed_data(
            timezone_service,
            location_service,
            plane_service,
            flight_service,
            pilot_service,
            passenger_service,
        )

    print("\n")
    print(
        """Welcome to the \"Flight Management Tool\" by Bath Airways, please choose from the following menu options:\n """
    )

    # Main menu loop
    while True:
        print("1. Flights")
        print("2. Pilots")
        print("3. Locations")
        print("4. Timezones")
        print("5. Planes")
        print("6. Overview")
        print("0. Exit")

        choose_menu = input()

        match choose_menu:
            case "1":
                flight_ui.flight_flow()
            case "2":
                pilot_ui.pilot_flow()
            case "3":
                location_ui.location_flow()
            case "4":
                timezone_ui.timezone_flow()
            case "5":
                plane_ui.plane_flow()
            case "6":
                overview_ui.overview_flow()
            case "0":
                print("Session ended...")
                exit(0)
            case _:
                print("Invalid Choice")


if __name__ == "__main__":
    main()
