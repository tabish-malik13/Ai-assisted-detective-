from typing import TypedDict


class InvestigationState(TypedDict):
    trace_id: str
    service: str
    message: str
    historic_context: str
    root_cause: str
    remediation_plan: str
