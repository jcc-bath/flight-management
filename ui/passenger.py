from model.passenger import PassengerManifest
from service.passenger import PassengerService
from utils.result_formatter import result_formatter


class PassengerUI:
    def __init__(self, passengerService: PassengerService):
        self.passengerService = passengerService

    def passenger_menu(self):
        print("\n")
        print(" 1. View Passengers")
        print(" 2. Add Passenger")
        print(" 3. Remove Passenger")
        print(" 0. Main Menu\n")

    def insert(self, flight_id: str):
        if flight_id is None:
            raise Exception("Flight ID can't be null")

        print("\n=== Add New Passenger ===\n")

        try:
            self.passengerService.validate_flight_capacity(flight_id)
        except Exception as e:
            print(f"\n{str(e)}")
            return

        while True:
            passport_input = input("Enter passport number: ").strip()
            try:
                passport_number = self.passengerService.validate_passport_number(
                    passport_input
                )
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Passenger creation cancelled.")
                    return

        while True:
            first_name_input = input("Enter first name: ").strip()
            try:
                first_name = self.passengerService.validate_first_name(first_name_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Passenger creation cancelled.")
                    return

        while True:
            last_name_input = input("Enter last name: ").strip()
            try:
                last_name = self.passengerService.validate_last_name(last_name_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Passenger creation cancelled.")
                    return

        while True:
            nationality_input = input("Enter nationality: ").strip()
            try:
                nationality = self.passengerService.validate_nationality(
                    nationality_input
                )
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Passenger creation cancelled.")
                    return

        while True:
            phone_input = input("Enter phone number: ").strip()
            try:
                phone_number = self.passengerService.validate_phone_number(phone_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Passenger creation cancelled.")
                    return

        while True:
            seat_input = input("Enter seat number (e.g., 12A): ").strip()
            try:
                seat_number = self.passengerService.validate_seat_number(
                    seat_input, flight_id
                )
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Passenger creation cancelled.")
                    return

        try:
            self.passengerService.add_passenger_to_flight(
                flight_id,
                passport_number,
                first_name,
                last_name,
                nationality,
                phone_number,
                seat_number,
            )
            print("\nPassenger added successfully!")
        except Exception as e:
            print(f"\n{str(e)}")

    def remove(self, flight_id: str):
        if flight_id is None:
            raise Exception("Flight ID can't be null")

        passengers = self.passengerService.view_passengers_on_flight(flight_id)

        if not passengers or len(passengers) == 0:
            print("\nNo passengers on this flight!")
            return

        print("\nPassengers on this flight:")
        result_formatter(
            PassengerManifest.display(),
            [p.to_dict() for p in passengers],
        )

        passport_number = input(
            "\nEnter the passport number of the passenger to remove: "
        ).strip()

        if not passport_number:
            print("Invalid passport number")
            return

        try:
            self.passengerService.remove_from_flight(flight_id, passport_number)
            print(f"Passenger {passport_number} removed from flight successfully!")
        except Exception as e:
            print(f"Error removing passenger: {e}")

    def passenger_flow(self, flight_id):
        self.passenger_menu()
        selection = input()
        if selection == "1":
            passengers = self.passengerService.view_passengers_on_flight(flight_id)
            if passengers is not None and len(passengers) >= 1:
                result_formatter(
                    PassengerManifest.display(),
                    [p.to_dict() for p in passengers],
                )
            else:
                print("\nNo passengers found on this flight!")
            self.passenger_flow(flight_id)

        elif selection == "2":
            self.insert(flight_id)
            self.passenger_flow(flight_id)

        elif selection == "3":
            self.remove(flight_id)
            self.passenger_flow(flight_id)

        elif selection == "0":
            return
        else:
            print("Invalid Input \n")
            self.passenger_flow(flight_id)
