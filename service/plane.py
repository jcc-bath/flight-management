from repository.plane import PlaneRepository
from model.plane import Plane
from service.airport import LocationService
from utils.datetime_utils import convert_to_utc


class PlaneService:
    def __init__(self, pr: PlaneRepository, ds: LocationService):
        self.pr = pr
        self.ds = ds

    def validate_call_sign(self, call_sign: str) -> str:
        if not call_sign or not call_sign.strip():
            raise Exception("Call sign cannot be empty")

        call_sign = call_sign.strip().upper()

        existing_planes = self.pr.view()
        existing_call_signs = [p.call_sign for p in existing_planes]

        if call_sign in existing_call_signs:
            raise Exception(
                f"Call sign '{call_sign}' already exists and must be unique"
            )

        return call_sign

    def validate_model(self, model: str) -> str:
        if not model or not model.strip():
            raise Exception("Plane model cannot be empty")

        return model.strip()

    def validate_capacity(self, capacity_str: str) -> int:
        if isinstance(capacity_str, int):
            if capacity_str < 1:
                raise Exception("Capacity must be at least 1")
            return capacity_str
        else:
            try:
                capacity = int(capacity_str.strip())
            except Exception:
                raise Exception("Capacity must be a valid number")
            if capacity < 1:
                raise Exception("Capacity must be at least 1")

        return capacity

    def validate_location(self, airport: str) -> str:
        if not airport or not airport.strip():
            raise Exception("Airport cannot be empty")

        airport = airport.strip().upper()

        if len(airport) != 3:
            raise Exception("Airport must be a valid 3-letter IATA code")

        if self.ds:
            location_obj = self.ds.find_location(airport)
            if location_obj is None:
                raise Exception(
                    f"Airport '{airport}' is not a valid airport in the system"
                )

        return airport

    def create_plane(
        self, call_sign: str, model: str, capacity_str: str, airport: str
    ) -> Plane:

        validated_call_sign = self.validate_call_sign(call_sign)
        validated_model = self.validate_model(model)
        validated_capacity = self.validate_capacity(capacity_str)
        validated_location = self.validate_location(airport)

        plane = Plane()
        plane.set_call_sign(validated_call_sign)
        plane.set_model(validated_model)
        plane.set_capacity(validated_capacity)
        plane.set_location(validated_location)

        self.pr.add(plane)
        return plane

    def view_all_planes(self) -> list[Plane]:
        return self.pr.view()

    def available_planes(self, origin_id: str, departure) -> list[Plane]:
        utc_adjust = self.ds.find_location_timezone_adjustment(origin_id)

        return self.pr.available_planes(
            origin_id, convert_to_utc(departure, utc_adjust)
        )
