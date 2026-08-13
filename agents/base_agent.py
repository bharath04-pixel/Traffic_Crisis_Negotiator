"""Base Agent class for the Traffic Crisis Negotiator system."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentProposal:
    """Represents a proposal from an agent during negotiation."""

    agent_name: str
    action: str
    justification: str
    confidence: float
    affected_components: list[str] = field(default_factory=list)
    constraints_violated: list[str] = field(default_factory=list)
    evidence: dict[str, Any] = field(default_factory=dict)
    simulation_results: dict[str, Any] = field(default_factory=dict)
    score: float = 0.0
    is_hard_constraint: bool = False


@dataclass
class NegotiationContext:
    """Context shared among agents during negotiation."""

    situation: dict[str, Any]
    incident_info: dict[str, Any]
    network_state: dict[str, Any]
    constraints: dict[str, Any] = field(default_factory=dict)
    simulation_results: dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Abstract base class for all Traffic Crisis Negotiator agents."""

    def __init__(self, name: str, priority: float = 1.0):
        self.name = name
        self.priority = priority

    @abstractmethod
    def analyze_situation(self, context: NegotiationContext) -> AgentProposal:
        """Analyze the current situation and propose an action."""

    @abstractmethod
    def can_accept_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> bool:
        """Check if this agent can accept a given proposal."""

    @abstractmethod
    def object_to_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> str | None:
        """Object to a proposal if it violates this agent's constraints."""

    @property
    @abstractmethod
    def agent_type(self) -> str:
        """Return the type/role of this agent."""

    def negotiate(
        self, proposals: list[AgentProposal], context: NegotiationContext
    ) -> list[AgentProposal]:
        """Default negotiation behavior - accept proposals that don't violate constraints."""
        accepted = []
        for proposal in proposals:
            if self.can_accept_proposal(proposal, context):
                accepted.append(proposal)
            else:
                objection = self.object_to_proposal(proposal, context)
                if objection:
                    # Store objection for coordinator
                    proposal.constraints_violated.append(objection)
        return accepted

    def to_dict(self) -> dict[str, Any]:
        """Serialize agent state to dictionary."""
        return {
            "name": self.name,
            "type": self.agent_type,
            "priority": self.priority,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BaseAgent":
        """Create agent from dictionary data."""
        raise NotImplementedError("Subclasses must implement from_dict")
