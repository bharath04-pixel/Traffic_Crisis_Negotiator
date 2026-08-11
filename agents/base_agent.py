"""Base Agent class for the Traffic Crisis Negotiator system."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
import json


@dataclass
class AgentProposal:
    """Represents a proposal from an agent during negotiation."""
    agent_name: str
    action: str
    justification: str
    confidence: float
    affected_components: List[str] = field(default_factory=list)
    constraints_violated: List[str] = field(default_factory=list)
    evidence: Dict[str, Any] = field(default_factory=dict)
    simulation_results: Dict[str, Any] = field(default_factory=dict)
    score: float = 0.0
    is_hard_constraint: bool = False


@dataclass
class NegotiationContext:
    """Context shared among agents during negotiation."""
    situation: Dict[str, Any]
    incident_info: Dict[str, Any]
    network_state: Dict[str, Any]
    constraints: Dict[str, Any] = field(default_factory=dict)
    simulation_results: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Abstract base class for all Traffic Crisis Negotiator agents."""
    
    def __init__(self, name: str, priority: float = 1.0):
        self.name = name
        self.priority = priority
    
    @abstractmethod
    def analyze_situation(self, context: NegotiationContext) -> AgentProposal:
        """Analyze the current situation and propose an action."""
        pass
    
    @abstractmethod
    def can_accept_proposal(self, proposal: AgentProposal, context: NegotiationContext) -> bool:
        """Check if this agent can accept a given proposal."""
        pass
    
    @abstractmethod
    def object_to_proposal(self, proposal: AgentProposal, context: NegotiationContext) -> Optional[str]:
        """Object to a proposal if it violates this agent's constraints."""
        pass
    
    @property
    @abstractmethod
    def agent_type(self) -> str:
        """Return the type/role of this agent."""
        pass
    
    def negotiate(self, proposals: List[AgentProposal], context: NegotiationContext) -> List[AgentProposal]:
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
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize agent state to dictionary."""
        return {
            "name": self.name,
            "type": self.agent_type,
            "priority": self.priority,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BaseAgent":
        """Create agent from dictionary data."""
        raise NotImplementedError("Subclasses must implement from_dict")



