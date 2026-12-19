"""Fixture that leaks a reference field into the payload."""
from .toy import Toy


class Leaky(Toy):
    id = "leaky"
    leak = True


BENCHMARK = Leaky()
