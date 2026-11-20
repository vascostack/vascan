from abc import ABC, abstractmethod
from ..models import Finding


class BaseModule(ABC):
    name: str = "base"
    description: str = ""
    active: bool = False  

    @abstractmethod
    def run(self, ctx: dict) -> list[Finding]:
        ...