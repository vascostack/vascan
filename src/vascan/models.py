from dataclasses import dataclass, field, asdict

SEVERITY_ORDER = {"info": 0, "low": 1, "medium": 2, "high": 3}


@dataclass
class Finding:
    module: str
    severity: str          
    title: str
    url: str = ""
    detail: str = ""
    evidence: str = ""
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def rank(self) -> int:
        return SEVERITY_ORDER.get(self.severity, 0)