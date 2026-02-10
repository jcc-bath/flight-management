from repository.timezone import TimezoneRepository
from model.timezone import Timezone
import re


OFFSET = re.compile(r"^([+-])(0[0-9]|1[0-9]|2[0-3]):([0-5][0-9])$")


class TimezoneService:
    def __init__(self, timezoneRepo: TimezoneRepository):
        self.timezoneRepo = timezoneRepo

    def validate_timezone_id(self, timezone_id: str) -> str:
        if not timezone_id or not timezone_id.strip():
            raise Exception("Timezone ID cannot be empty")

        timezone_id = timezone_id.strip()

        if self.timezoneRepo.find(timezone_id) is None:
            raise Exception(f"'{timezone_id}' is not a timezone in our system")

        return timezone_id

    def validate_utc_adjustment(self, utc_adjustment: str) -> str:

        if not utc_adjustment or not utc_adjustment.strip():
            raise Exception("UTC adjustment cannot be empty")

        utc_adjustment = utc_adjustment.strip()

        if not re.match(OFFSET, utc_adjustment):
            raise Exception(
                "UTC adjustment must be in format '+HH:MM' or '-HH:MM' (e.g., '+05:00', '-08:00')"
            )

        return utc_adjustment

    def create_timezone(self, timezone_id: str, name: str, utc_adjustment: str):

        value = self.validate_utc_adjustment(utc_adjustment)

        timezone = Timezone()
        timezone.set_id(timezone_id.strip())
        timezone.set_utc_adjustment(value)
        timezone.set_name(name)

        try:
            self.timezoneRepo.insert(timezone)
        except Exception as e:
            raise Exception(f"Database error: {str(e)}")

    def find(self, timezone_id: str):
        return self.timezoneRepo.find(timezone_id)

    def view_all_timezones(self) -> list:
        return self.timezoneRepo.view_all()
