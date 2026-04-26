from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable, DefaultDict, Dict, List


@dataclass
class Event:
    name: str
    payload: Dict
    timestamp: datetime = field(default_factory=datetime.utcnow)


class EventBus:
    def __init__(self) -> None:
        self._subs: DefaultDict[str, List[Callable[[Event], None]]] = defaultdict(list)
        self.history: List[Event] = []

    def publish(self, name: str, payload: Dict) -> None:
        event = Event(name=name, payload=payload)
        self.history.append(event)
        for callback in self._subs[name]:
            callback(event)

    def subscribe(self, event_name: str, callback: Callable[[Event], None]) -> None:
        self._subs[event_name].append(callback)
