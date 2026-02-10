class Timezone:
    id: str
    name: str
    utc_adjustment: str

    def __init__(self, id=None, name=None, utc_adjustment=None):
        self.id = id
        self.name = name
        self.utc_adjustment = utc_adjustment

    def set_id(self, id: str):
        self.id = id

    def set_name(self, name: str):
        self.name = name

    def set_utc_adjustment(self, utc: str):
        self.utc_adjustment = utc

    def str(self) -> str:
        return f"{self.id}, {self.name}, {self.utc_adjustment}"
