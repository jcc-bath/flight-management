class Pilot:
    licence: str
    first_name: str
    last_name: str
    nationality: str
    phone_number: str
    airport: str

    @staticmethod
    def display() -> list:
        return [
            "Licence",
            "First Name",
            "Last Name",
            "Nationality",
            "Phone Number",
            "Airport",
        ]

    def __init__(
        self,
        licence=None,
        first_name=None,
        last_name=None,
        nationality=None,
        phone_number=None,
        airport=None,
    ):
        self.licence = licence
        self.first_name = first_name
        self.last_name = last_name
        self.nationality = nationality
        self.phone_number = phone_number
        self.airport = airport

    def to_dict(self):
        """Convert to dictionary using display headers as keys."""
        return {
            "Licence": self.licence,
            "First Name": self.first_name,
            "Last Name": self.last_name,
            "Nationality": self.nationality,
            "Phone Number": self.phone_number,
            "Airport": self.airport,
        }

    def set_licence(self, licence: str):
        self.licence = licence

    def set_first_name(self, first_name: str):
        self.first_name = first_name

    def set_last_name(self, last_name: str):
        self.last_name = last_name

    def set_nationality(self, nationality: str):
        self.nationality = nationality

    def set_phone_number(self, phone_number: str):
        self.phone_number = phone_number

    def set_location(self, airport: str):
        self.airport = airport
