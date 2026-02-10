from service.plane import PlaneService
from utils.result_formatter import result_formatter


class PlaneUI:
    def __init__(self, planeService: PlaneService):
        self.planeService = planeService

    def plane_menu(self):
        print("\n")
        print(" 1. View Planes")
        print(" 2. Add Plane")
        print(" 0. Main Menu\n")

    def add_plane(self) -> None:
        print("\n=== Add New Plane ===\n")

        while True:
            call_sign_input = input("Enter call sign: ").strip()
            try:
                call_sign = self.planeService.validate_call_sign(call_sign_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Plane creation cancelled.")
                    return

        while True:
            model_input = input("Enter plane model: ").strip()
            try:
                model = self.planeService.validate_model(model_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Plane creation cancelled.")
                    return

        while True:
            capacity_input = input("Enter plane capacity: ").strip()
            try:
                capacity = str(self.planeService.validate_capacity(capacity_input))
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Plane creation cancelled.")
                    return

        while True:
            location_input = input("Enter plane airport (IATA code): ").strip()
            try:
                airport = self.planeService.validate_location(location_input)
                break
            except Exception as e:
                print(f"\n{str(e)}")
                retry = input("Try again? (yes/no): ").strip().lower()
                if retry != "yes":
                    print("Plane creation cancelled.")
                    return

        try:
            self.planeService.create_plane(call_sign, model, capacity, airport)
            print("\nPlane added successfully!")
        except Exception as e:
            print(f"\n{str(e)}")

    def plane_flow(self):
        self.plane_menu()
        selection = input()
        if selection == "1":
            planes = self.planeService.view_all_planes()
            if planes is not None and len(planes) >= 1:
                result_formatter(
                    ["Call Sign", "Model", "Capacity", "Airport"],
                    [p.to_dict() for p in planes],
                )
            else:
                print("\n No planes found!")
            self.plane_flow()

        elif selection == "2":
            self.add_plane()
            self.plane_flow()
        elif selection == "0":
            None
        else:
            print("Invalid Input \n")
            self.plane_flow()
