from model.pilot import Pilot
from service.pilot import PilotService
from utils.result_formatter import result_formatter


class PilotUI:
    def __init__(self, pilotService: PilotService):
        self.pilotService = pilotService

    def pilot_menu(self):
        print("\n")
        print("1. View Pilots")
        print("2. Add Pilot")
        print("3. Remove Pilot")
        print("4. View Pilot Schedule")
        print("0. Main Menu\n")

    def add_pilot(self) -> None:

        print("\n=== Add New Pilot ===\n")

        while True:
            licence_input = input("Enter pilot licence: ").strip()
            try:
                licence = self.pilotService.validate_licence(licence_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Pilot creation cancelled.")
                    return

        while True:
            first_name_input = input("Enter first name: ").strip()
            try:
                first_name = self.pilotService.validate_first_name(first_name_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Pilot creation cancelled.")
                    return

        while True:
            last_name_input = input("Enter last name: ").strip()
            try:
                last_name = self.pilotService.validate_last_name(last_name_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Pilot creation cancelled.")
                    return

        while True:
            nationality_input = input("Enter nationality: ").strip()
            try:
                nationality = self.pilotService.validate_nationality(nationality_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Pilot creation cancelled.")
                    return

        while True:
            phone_input = input("Enter phone number: ").strip()
            try:
                phone_number = self.pilotService.validate_phone_number(phone_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Pilot creation cancelled.")
                    return

        while True:
            location_input = input("Enter airport (IATA code): ").strip()
            try:
                airport = self.pilotService.validate_location(location_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Pilot creation cancelled.")
                    return

        try:
            self.pilotService.create_pilot(
                licence, first_name, last_name, nationality, phone_number, airport
            )
            print("\nPilot added successfully!")
        except Exception as e:
            print(f"\n{str(e)}")

    def remove_pilot(self):
        pilots = self.pilotService.view_all_pilots()

        if not pilots or len(pilots) == 0:
            print("\nNo pilots found!")
            return

        print("\nAll Pilots:")
        result_formatter(
            Pilot.display(),
            [p.to_dict() for p in pilots],
        )

        licence = input("\nEnter the licence of the pilot to remove: ").strip()

        if not licence:
            print("Invalid licence")
            return

        # Confirm deletion
        confirm = (
            input(
                f"Are you sure you want to delete pilot {licence}? This may affect flight assignments. (yes/no): "
            )
            .strip()
            .lower()
        )

        if confirm != "yes":
            print("Pilot deletion cancelled")
            return

        try:
            self.pilotService.delete_pilot(licence)
            print(f"Pilot {licence} deleted successfully!")
        except Exception as e:
            if "FOREIGN KEY constraint failed" in str(e):
                print(
                    "Error: Pilot is assigned to flights and cannot be deleted. Please remove the pilot from all flights before deletion."
                )
                return
            else:
                print(f"Error deleting pilot: {e}")
                return

    def view_pilot_schedule(self):
        print("\n=== View Pilot Schedule ===\n")
        print("Search Options:")
        print(" 1. Search by Pilot Licence (ID)")
        print(" 2. Search by Last Name")
        print(" 0. Cancel\n")

        choice = input("Select search option: ").strip()

        if choice == "0":
            return

        pilot_licence = None

        if choice == "1":
            # Search by ID
            licence_input = input("\nEnter pilot licence: ").strip()
            if not licence_input:
                print("Invalid licence")
                return

            pilot = None

            try:
                pilot = self.pilotService.get_pilot_by_licence(licence_input)
            except Exception as e:
                print(f"\n{str(e)}")
                return

            if not pilot:
                print(f"\nNo pilot found with licence: {licence_input}")
                return

            pilot_licence = pilot.licence

            print(
                f"\nPilot found: {pilot.first_name} {pilot.last_name} (Licence: {pilot.licence})"
            )

        elif choice == "2":
            # Search by last name
            last_name_input = input("\nEnter last name (or part of it): ").strip()
            if not last_name_input:
                print("Invalid last name")
                return

            pilots = self.pilotService.search_pilots_by_last_name(last_name_input)

            if not pilots or len(pilots) == 0:
                print(f"\nNo pilots found with last name matching: {last_name_input}")
                return

            print("\nMatching Pilots:")
            result_formatter(
                Pilot.display(),
                [p.to_dict() for p in pilots],
            )

            licence_input = input(
                "\nEnter the licence of the pilot to view schedule: "
            ).strip()
            if not licence_input:
                print("Invalid licence")
                return

            pilot_licences = [p.licence for p in pilots]
            if licence_input.upper() not in pilot_licences:
                print(f"\nLicence {licence_input} not found in the search results")
                return

            pilot_licence = licence_input.upper()

        else:
            print("Invalid option")
            return

        if pilot_licence is None:
            print("Incorrect pilot's licence")
            return

        schedule = self.pilotService.get_pilot_schedule(pilot_licence)

        if not schedule or len(schedule) == 0:
            print(f"\nNo upcoming flights found for pilot {pilot_licence}")
            return

        print(f"\n=== Upcoming Flights for Pilot {pilot_licence} ===\n")
        headers = [
            "Origin",
            "Departure Time",
            "Airport",
            "Arrival Time",
            "Plane",
            "Plane Capacity",
            "Passenger Count",
        ]
        rows = [dict(zip(headers, row)) for row in schedule]
        result_formatter(headers, rows)

    def pilot_flow(self):
        self.pilot_menu()
        selection = input()
        if selection == "1":
            pilots = self.pilotService.view_all_pilots()

            if pilots is not None and len(pilots) >= 1:
                rows = [
                    {
                        "Pilot's Licence": p.licence,
                        "First Name": p.first_name,
                        "Last Name": p.last_name,
                        "Nationality": p.nationality,
                        "Phone Number": p.phone_number,
                        "Airport": p.airport,
                    }
                    for p in pilots
                ]
                result_formatter(
                    [
                        "Pilot's Licence",
                        "First Name",
                        "Last Name",
                        "Nationality",
                        "Phone Number",
                        "Airport",
                    ],
                    rows,
                )
            else:
                print("\nNo pilots found!")

            self.pilot_flow()

        elif selection == "2":
            self.add_pilot()
            self.pilot_flow()

        elif selection == "3":
            self.remove_pilot()
            self.pilot_flow()

        elif selection == "4":
            self.view_pilot_schedule()
            self.pilot_flow()

        elif selection == "0":
            return
        else:
            print("Invalid Input \n")
            self.pilot_flow()
