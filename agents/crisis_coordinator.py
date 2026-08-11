"""Crisis Coordinator Agent for the Traffic Crisis Negotiator system."""

from .base_agent import BaseAgent, AgentProposal, NegotiationContext
from .incident_management import IncidentManagementAgent
from .public_transportation import PublicTransportationAgent
from .pedestrian_safety import PedestrianSafetyAgent
from typing import Any, Dict, List, Optional
import json
import copy


class CrisisCoordinator(BaseAgent):
    """Central decision-making agent that mediates between domain agents."""
    
    @property
    def agent_type(self) -> str:
        return "crisis_coordinator"
    
    def analyze_situation(self, context: NegotiationContext) -> AgentProposal:
        # This agent doesn't propose actions directly - it coordinates
        return AgentProposal(
            agent_name=self.name,
            action="coordinate_negotiation",
            justification="Analyzing proposals from all domain agents and selecting optimal strategy",
            confidence=1.0,
            affected_components=[],
        )
    
    def negotiate(self, proposals: List[AgentProposal], context: NegotiationContext) -> AgentProposal:
        """Main negotiation method - coordinates all agents and selects final plan."""
        
        # Step 1: Separate hard-constraint violations from soft trade-offs
        hard_constraint_proposals = []
        soft_constraint_proposals = []
        
        for proposal in proposals:
            is_hard = self._has_hard_constraints(proposal)
            if is_hard:
                hard_constraint_proposals.append(proposal)
            else:
                soft_constraint_proposals.append(proposal)
        
        # Step 2: If any hard constraints violated, filter proposals
        if hard_constraint_proposals:
            # Keep only proposals that don't violate hard constraints
            feasible_proposals = [p for p in soft_constraint_proposals 
                                  if not self._violates_hard_constraints(p, hard_constraint_proposals)]
        else:
            feasible_proposals = soft_constraint_proposals
        
        # Step 3: Run What-If simulation on feasible proposals
        if feasible_proposals:
            simulated_results = self._simulate_plans(feasible_proposals, context)
        else:
            # No feasible proposals - need to find a completely different approach
            simulated_results = {}
        
        # Step 4: Score plans using weighted decision framework
        if simulated_results:
            scored_plans = self._score_plans(simulated_results, context)
        else:
            scored_plans = self._fallback_scoring(feasible_proposals, context)
        
        # Step 5: Select best plan
        if scored_plans:
            best_plan = max(scored_plans, key=lambda x: x["score"])
            selected_action = best_plan["action"]
            score = best_plan["score"]
            explanation = self._generate_explanation(best_plan, context)
        else:
            # Fallback: no plan found, default to monitoring
            selected_action = "monitor_current_state"
            score = 0
            explanation = "No viable plan found - maintaining current state"
        
        return AgentProposal(
            agent_name=self.name,
            action=selected_action,
            justification=explanation,
            confidence=0.95,
            affected_components=[],
            simulation_results=simulated_results,
            score=score,
        )
    
    def _has_hard_constraints(self, proposal: AgentProposal) -> bool:
        """Check if a proposal violates any hard constraints."""
        # Check constraints_violated for hard constraint types
        hard_types = ["pedestrian_safety", "school_zone", "emergency_access", 
                      "blocked_road", "unsafe_configuration"]
        violated = proposal.constraints_violated or []
        return any(ht in str(c).lower() for ht in hard_types for c in violated)
    
    def _violates_hard_constraints(self, proposal: AgentProposal, 
                                   hard_proposals: List[AgentProposal]) -> bool:
        """Check if proposal would violate hard constraints already violated by others."""
        # If any hard proposal already violated a constraint, don't compound violations
        all_violations = set()
        for hp in hard_proposals:
            for v in (hp.constraints_violated or []):
                all_violations.add(v.lower())
        
        proposal_violations = set()
        for v in (proposal.constraints_violated or []):
            proposal_violations.add(v.lower())
        
        # Check if proposal adds new hard constraint violations
        new_violations = proposal_violations - all_violations
        return len(new_violations) > 0
    
    def _simulate_plans(self, proposals: List[AgentProposal], 
                        context: NegotiationContext) -> Dict[str, Any]:
        """Run What-If simulation on candidate plans."""
        # Simplified simulation - in production would be more sophisticated
        results = {}
        
        for i, proposal in enumerate(proposals):
            # Estimate impacts based on proposal action and context
            action = proposal.action
            evidence = proposal.evidence or {}
            
            # Simulate based on action type
            if "emergency_priority" in action.lower() or "emergency" in action.lower():
                # Emergency plans: reduce emergency response time, may increase congestion
                results[f"plan_{i}"] = {
                    "action": action,
                    "emergency_response_time_reduction": 0.35 + (i * 0.05),
                    "congestion_increase": 0.10 - (i * 0.02),
                    "public_transit_delay": 0.05 + (i * 0.01),
                    "pedestrian_impact": 0.02,
                    "score_before_constraints": 0.85 - (i * 0.1),
                }
            elif "divert" in action.lower() or "redistribute" in action.lower():
                # Diversion plans: redistribute traffic
                results[f"plan_{i}"] = {
                    "action": action,
                    "emergency_response_time_reduction": 0.10 + (i * 0.02),
                    "congestion_decrease": 0.20 - (i * 0.03),
                    "public_transit_delay": 0.15 + (i * 0.02),
                    "pedestrian_impact": 0.01 + (i * 0.01),
                    "score_before_constraints": 0.75 - (i * 0.05),
                }
            else:
                # General traffic management
                results[f"plan_{i}"] = {
                    "action": action,
                    "emergency_response_time_reduction": 0.15 + (i * 0.01),
                    "congestion_decrease": 0.15 - (i * 0.02),
                    "public_transit_delay": 0.10 + (i * 0.01),
                    "pedestrian_impact": 0.01,
                    "score_before_constraints": 0.70 - (i * 0.03),
                }
        
        return results
    
    def _score_plans(self, simulated_results: Dict[str, Any], 
                     context: NegotiationContext) -> List[Dict[str, Any]]:
        """Score plans using weighted decision framework."""
        # Default weights (can be configured per city policy)
        weights = {
            "emergency_response": 0.30,
            "congestion_reduction": 0.25,
            "public_transit_priority": 0.20,
            "pedestrian_safety": 0.15,
            "environmental_impact": 0.10,
        }
        
        # Get context preferences
        priorities = context.constraints.get("priorities", weights)
        
        scored = []
        for plan_id, result in simulated_results.items():
            # Weighted score calculation
            score = (
                result.get("emergency_response_time_reduction", 0) * priorities["emergency_response"] +
                result.get("congestion_decrease", 0) * priorities["congestion_reduction"] +
                (1 - result.get("public_transit_delay", 1)) * priorities["public_transit_priority"] +
                (1 - result.get("pedestrian_impact", 1)) * priorities["pedestrian_safety"]
            )
            
            # Apply hard constraint penalties
            hard_penalty = result.get("pedestrian_impact", 0) * 2.0  # Heavy penalty for pedestrian impact
            score = score - hard_penalty
            
            scored.append({
                "action": result["action"],
                "score": max(score, 0),  # Ensure non-negative
                "plan_id": plan_id,
                "details": result,
            })
        
        return scored
    
    def _fallback_scoring(self, proposals: List[AgentProposal], 
                          context: NegotiationContext) -> List[Dict[str, Any]]:
        """Fallback scoring when no simulations ran."""
        scored = []
        for i, proposal in enumerate(proposals):
            # Simple confidence-based scoring
            score = proposal.confidence * (1.0 - (i * 0.1))
            scored.append({
                "action": proposal.action,
                "score": max(score, 0),
                "plan_id": f"fallback_{i}",
                "details": {"proposal": proposal},
            })
        return scored
    
    def _generate_explanation(self, plan: Dict[str, Any], context: NegotiationContext) -> str:
        """Generate human-readable explanation of why this plan was selected."""
        action = plan["action"]
        score = plan["score"]
        details = plan.get("details", {})
        
        components = []
        
        # Include key metrics from the simulation
        if "emergency_response_time_reduction" in details:
            reduction = details["emergency_response_time_reduction"]
            components.append(f"reduces emergency response time by {reduction*100:.0f}%")
        
        if "congestion_decrease" in details:
            decrease = details["congestion_decrease"]
            components.append(f"reduces network congestion by {decrease*100:.0f}%")
        
        if "public_transit_delay" in details:
            delay = details["public_transit_delay"]
            components.append(f"minimizes public transit delay ({delay*100:.0f}%)")
        
        if "pedestrian_impact" in details:
            impact = details["pedestrian_impact"]
            components.append(f"maintains pedestrian safety ({ (1-impact)*100:.0f}% compliance)")
        
        reason = ". ".join(components) if components else "based on weighted criteria"
        
        return f"Plan '{action}' selected with score {score:.2f} ({reason})"
    
    def can_accept_proposal(self, proposal: AgentProposal, context: NegotiationContext) -> bool:
        # Coordinator accepts any proposal that goes through proper negotiation
        return True
    
    def object_to_proposal(self, proposal: AgentProposal, context: NegotiationContext) -> Optional[str]:
        return None
    
    def negotiate_proposals(self, all_proposals: List[AgentProposal], 
                              context: NegotiationContext,
                              agents: List[BaseAgent]) -> AgentProposal:
        """Complete negotiation pipeline."""
        filtered_proposals: List[AgentProposal] = []

        for proposal in all_proposals:
            for agent in agents:
                if agent.name == proposal.agent_name:
                    continue
                objection = agent.object_to_proposal(proposal, context)
                if objection:
                    proposal.constraints_violated.append(objection)
                    if self._is_hard_constraint(objection):
                        proposal.is_hard_constraint = True
            if not self._has_hard_constraints(proposal):
                filtered_proposals.append(proposal)

        if not filtered_proposals:
            filtered_proposals = [p for p in all_proposals if not p.is_hard_constraint]

        return self.negotiate(filtered_proposals, context)

    def _is_hard_constraint(self, objection: str) -> bool:
        """Determine whether an objection is a hard constraint."""
        hard_keywords = ["safety", "emergency", "blocked", "school_zone", "critical", "unsafe"]
        return any(keyword in objection.lower() for keyword in hard_keywords)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize coordinator state to dictionary."""
        return {
            "name": self.name,
            "type": self.agent_type,
            "priority": self.priority,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CrisisCoordinator":
        """Create coordinator from dictionary data."""
        return cls(
            name=data.get("name", "Crisis_Coordinator"),
            priority=data.get("priority", 1.0),
        )
