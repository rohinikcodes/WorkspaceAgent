from dataclasses import dataclass
from datetime import datetime


@dataclass
class Activity:
    application_name: str
    window_title: str
    timestamp: datetime