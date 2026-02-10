class Airport:
    id: str
    name: str
    timezone: str

    def __init__(self, id=None, name=None, timezone=None):
        self.id = id
        self.name = name
        self.timezone = timezone

    def set_id(self, id: str):
        self.id = id

    def set_name(self, name: str):
        self.name = name

    def set_timezone(self, tz: str):
        self.timezone = tz

    def str(self) -> str:
        return f"{self.id}, {self.name}, {self.timezone}"

    def to_dict(self):
        return {
            "ID": self.id,
            "Airport": self.name,
            "Timezone": self.timezone,
        }
