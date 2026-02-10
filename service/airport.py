from repository.airport import LocationRepository
from service.timezone import TimezoneService
from model.airport import Airport


class LocationService:
    def __init__(self, locationRepo: LocationRepository, tzService: TimezoneService):
        self.locationRepo = locationRepo
        self.tzService = tzService

    def add_location(self, airport: Airport):
        if len(airport.id) != 3:
            raise Exception("IATA code must be three characters")

        self.tzService.validate_timezone_id(airport.timezone)

        self.locationRepo.insert(airport)

    def view_all_locations(self) -> list[Airport]:
        return self.locationRepo.view()

    def find_location_timezone_adjustment(self, code: str):
        return self.locationRepo.find_utc_adjustment_for_location(code)

    def find_location(self, code: str):
        return self.locationRepo.find(code)

    def delete_location(self, location_id: str):
        self.locationRepo.delete(location_id)
