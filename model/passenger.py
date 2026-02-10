class Passenger:
    passport_number: str
    first_name: str
    last_name: str
    nationality: str
    phone_number: str

    @staticmethod
    def display() -> list:
        return ["Passport", "First Name", "Last Name", "Nationality", "Phone"]

    def __init__(
        self,
        passport_number=None,
        first_name=None,
        last_name=None,
        nationality=None,
        phone_number=None,
    ):
        self.passport_number = passport_number
        self.first_name = first_name
        self.last_name = last_name
        self.nationality = nationality
        self.phone_number = phone_number

    def set_first_name(self, first_name: str):
        self.first_name = first_name

    def set_last_name(self, last_name: str):
        self.last_name = last_name

    def set_nationality(self, nationality: str):
        self.nationality = nationality

    def set_phone_number(self, phone_number: str):
        self.phone_number = phone_number


class PassengerManifest:
    passport_number: str
    first_name: str
    last_name: str
    nationality: str
    phone_number: str
    seat_number: str

    @staticmethod
    def display() -> list:
        return ["Passport", "First Name", "Last Name", "Nationality", "Phone", "Seat"]

    def __init__(
        self,
        passport_number=None,
        first_name=None,
        last_name=None,
        nationality=None,
        phone_number=None,
        seat_number=None,
    ):
        self.passport_number = passport_number
        self.first_name = first_name
        self.last_name = last_name
        self.nationality = nationality
        self.phone_number = phone_number
        self.seat_number = seat_number

    def to_dict(self):
        """Convert to dictionary using display headers as keys."""
        return {
            "Passport": self.passport_number,
            "First Name": self.first_name,
            "Last Name": self.last_name,
            "Nationality": self.nationality,
            "Phone": self.phone_number,
            "Seat": self.seat_number,
        }
