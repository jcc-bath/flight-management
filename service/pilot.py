from repository.pilot import PilotRepository
from model.pilot import Pilot
from service.airport import LocationService


class PilotService:
    def __init__(self, pilotRepo: PilotRepository, locationService: LocationService):
        self.pilotRepo = pilotRepo
        self.locationService = locationService

    def validate_licence(self, licence: str) -> str:
        if not licence or not licence.strip():
            raise Exception("Pilot licence cannot be empty")

        licence = licence.strip().upper()

        existing = self.pilotRepo.find(licence)
        if existing is not None:
            raise Exception(
                f"Pilot licence '{licence}' already exists and must be unique"
            )

        return licence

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

    def validate_location(self, airport: str) -> str:
        if not airport or not airport.strip():
            raise Exception("Airport cannot be empty")

        airport = airport.strip().upper()

        if len(airport) != 3:
            raise Exception("Airport must be a valid 3-letter IATA code")

        if self.locationService:
            location_obj = self.locationService.find_location(airport)
            if location_obj is None:
                raise Exception(
                    f"Airport '{airport}' is not a valid airport in the system"
                )

        return airport

    def create_pilot(
        self,
        licence: str,
        first_name: str,
        last_name: str,
        nationality: str,
        phone_number: str,
        airport: str,
    ) -> Pilot:
        validated_licence = self.validate_licence(licence)

        validated_first_name = self.validate_first_name(first_name)
        validated_last_name = self.validate_last_name(last_name)
        validated_nationality = self.validate_nationality(nationality)
        validated_phone = self.validate_phone_number(phone_number)
        validated_location = self.validate_location(airport)

        pilot = Pilot()
        pilot.set_licence(validated_licence)
        pilot.set_first_name(validated_first_name)
        pilot.set_last_name(validated_last_name)
        pilot.set_nationality(validated_nationality)
        pilot.set_phone_number(validated_phone)
        pilot.set_location(validated_location)

        self.pilotRepo.insert(pilot)
        return pilot

    def view_all_pilots(self) -> list[Pilot]:
        return self.pilotRepo.view()

    def delete_pilot(self, licence: str):
        self.pilotRepo.delete(licence)

    def search_pilots_by_last_name(self, last_name: str) -> list[Pilot]:
        if not last_name or not last_name.strip():
            return []
        return self.pilotRepo.search_by_last_name(last_name.strip())

    def get_pilot_by_licence(self, licence: str) -> Pilot:
        if not licence or not licence.strip():
            raise Exception("No licence provided")
        else:
            result = self.pilotRepo.find(licence.strip().upper())
            if result is None:
                raise Exception(f"Pilot with licence {licence} not found")
            return result

    def get_pilot_schedule(self, pilot_licence: str) -> list:
        if not pilot_licence or not pilot_licence.strip():
            return []
        return self.pilotRepo.get_pilot_schedule(pilot_licence.strip().upper())
