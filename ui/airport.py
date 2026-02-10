from model.airport import Airport
from service.airport import LocationService
from utils.result_formatter import result_formatter


class LocationUI:
    def __init__(self, locationService: LocationService):
        self.locationService = locationService

    def location_menu(self):
        print("\n")
        print("1. View locations")
        print("2. Add airport")
        print("3. Remove airport")
        print("0. Main menu\n")

    def add_location(self):
        airport = Airport()
        airport.set_id(str(input("Add IATA code: ")))
        airport.set_name(str(input("Add airport name: ")))
        airport.set_timezone(str((input("Add timezone ID: "))))
        try:
            self.locationService.add_location(airport)
            print("\nLocation added successfully!")
        except Exception as e:
            print(f"Error: {e}")
            self.add_location()

    def remove_location(self):
        locations = self.locationService.view_all_locations()

        if not locations or len(locations) == 0:
            print("\nNo locations found!")
            return

        print("=== Locations ===")
        result_formatter(
            ["ID", "Airport", "Timezone"], [l.to_dict() for l in locations]
        )

        location_id = (
            input("\nEnter the IATA code of the airport to remove: ").strip().upper()
        )

        if not location_id or len(location_id) != 3:
            print("\n")
            return

        confirm = (
            input(
                f"\nAre you sure you want to delete airport {location_id}? This may affect flights and planes. (yes/no): "
            )
            .strip()
            .lower()
        )

        if confirm != "yes":
            print("\nLocation deletion cancelled")
            return

        try:
            self.locationService.delete_location(location_id)
            print(f"\nLocation {location_id} deleted successfully!")
        except Exception as e:
            print(f"\nError deleting airport: {e}")

    def location_flow(self):
        self.location_menu()
        selection = input()
        match selection:
            case "1":
                locations = self.locationService.view_all_locations()
                if locations is not None and len(locations) >= 1:
                    print("\n=== Locations === \n")
                    result_formatter(
                        ["ID", "Airport", "Timezone"],
                        [l.to_dict() for l in locations],
                    )
                else:
                    print("\nNo locations found!")
                self.location_flow()
            case "2":
                self.add_location()
                self.location_flow()
            case "3":
                self.remove_location()
                self.location_flow()
            case "0":
                return
            case _:
                print("Invalid Input \n")
                self.location_flow()
