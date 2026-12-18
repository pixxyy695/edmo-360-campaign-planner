from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class BriefContext:
    event_type: str
    program: str
    title: str
    event_date: str
    event_time: str
    target_audience: str
    registration_goal: int
    paid_budget: float


class TextGenerator(ABC):
    """Single generation interface. Template and LLM providers both implement it."""

    name: str

    @abstractmethod
    def generate_ad(self, brief: BriefContext, channel: str, variation: int) -> dict:
        raise NotImplementedError

    @abstractmethod
    def generate_landing_page(self, brief: BriefContext, variation: int) -> dict:
        raise NotImplementedError

    @abstractmethod
    def generate_registration_form(self, brief: BriefContext, variation: int) -> dict:
        raise NotImplementedError
