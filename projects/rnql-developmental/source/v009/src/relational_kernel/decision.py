"""Non-numeric routing states. No hidden score or threshold exists here."""
from enum import Enum


class Decision(str, Enum):
    PASS = "PASS"
    BLOCK = "BLOCK"
    ROUTE = "ROUTE"
