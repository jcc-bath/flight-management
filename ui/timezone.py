from model.timezone import Timezone
from service.timezone import TimezoneService
from utils.result_formatter import result_formatter


class TimezoneUI:
    def __init__(self, timezoneService: TimezoneService):
        self.timezoneService = timezoneService

    def timezone_menu(self):
        print("\n")
        print(" 1. View Timezones")
        print(" 2. Add Timezone")
        print(" 0. Main Menu\n")

    def insert(self):
        timezone = Timezone()
        timezone.set_id(str(input("Add timezone code: ")))
        timezone.set_name(str(input("Add timezone name: ")))
        timezone.set_utc_adjustment(
            str((input("Add utc adjustent in +HH:mm or -HH:mm format: ")))
        )
        try:
            self.timezoneService.create_timezone(
                timezone.id, timezone.name, timezone.utc_adjustment
            )
            print("Timezone created")
        except Exception as e:
            print(e)
            self.insert()

    def timezone_flow(self):
        self.timezone_menu()
        selection = input()
        if selection == "1":
            timezones = self.timezoneService.view_all_timezones()
            if timezones is not None and len(timezones) >= 1:
                headers = ["ID", "Timezone", "UTC Adjustment"]
                rows = [dict(zip(headers, tz)) for tz in timezones]
                result_formatter(headers, rows)
            else:
                print("\n No planes found!")
            self.timezone_flow()

        elif selection == "2":
            self.insert()
            self.timezone_flow()
        elif selection == "0":
            None
        else:
            print("Invalid Input \n")
            self.timezone_flow()
