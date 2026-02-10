class Plane:
    call_sign: str
    model: str
    capacity: int
    airport: str

    def __init__(self, call_sign=None, model=None, capacity=None, airport=None):
        self.call_sign = call_sign
        self.model = model
        self.capacity = capacity
        self.airport = airport

    def set_call_sign(self, call_sign: str):
        if call_sign and call_sign.strip():
            self.call_sign = call_sign.strip()

    def set_model(self, model: str):
        if model and model.strip():
            self.model = model.strip()

    def set_capacity(self, capacity):
        if capacity is not None and str(capacity).strip():
            try:
                self.capacity = int(capacity)
            except Exception:
                raise Exception(f"Capacity must be a valid number, got: {capacity}")

    def set_location(self, airport: str):
        if airport and airport.strip():
            self.airport = airport.strip()

    def str(self) -> str:
        return f"{self.call_sign}, {self.model}, {self.capacity}"

    def to_dict(self):
        """Convert to dictionary for result_formatter."""
        return {
            "Call Sign": self.call_sign,
            "Model": self.model,
            "Capacity": self.capacity,
            "Airport": self.airport,
        }
