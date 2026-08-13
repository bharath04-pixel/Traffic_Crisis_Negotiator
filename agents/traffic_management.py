"""Traffic Management Agent for the Traffic Crisis Negotiator system."""

from .base_agent import AgentProposal, BaseAgent, NegotiationContext


class TrafficManagementAgent(BaseAgent):
    """Agent responsible for moment-to-moment health of the road network."""

    @property
    def agent_type(self) -> str:
        return "traffic_management"

    def analyze_situation(self, context: NegotiationContext) -> AgentProposal:
        # Analyze traffic flow, density, queue lengths
        network_state = context.network_state

        # Identify congested junctions
        congested_junctions = []
        for junction_id, data in network_state.get("junctions", {}).items():
            capacity = data.get("capacity", 100)
            vehicle_count = data.get("vehicle_count", 0)
            occupancy = (vehicle_count / capacity) * 100 if capacity > 0 else 0
            if occupancy > 70:
                congested_junctions.append(
                    {
                        "id": junction_id,
                        "occupancy": occupancy,
                        "queue_length": vehicle_count,
                    }
                )

        # Recommend signal timing modifications
        recommendations = []
        if congested_junctions:
            for j in congested_junctions[:3]:  # Top 3 congested
                junction_id = j.get("id") or j.get("name") or "unknown"
                occupancy = j.get("occupancy", 0)
                recommendations.append(
                    {
                        "type": "signal_timing",
                        "target": junction_id,
                        "modification": (
                            "extend_green" if occupancy > 85 else "adjust_phasing"
                        ),
                        "parameter": f"extend_by_{int(occupancy * 0.2)}_seconds",
                        "occupancy": occupancy,
                    }
                )

        justification = (
            "No critical congestion"
            if not recommendations
            else f"Found {len(congested_junctions)} congested junctions. "
            + "; ".join(
                [
                    f"Junction {r.get('target', 'unknown')} at {r.get('occupancy', 0):.1f}% occupancy"
                    for r in recommendations
                ]
            )
        )

        action_str = (
            " ".join(
                [
                    f"{r['type']}({r['target']},{r['modification']})"
                    for r in recommendations
                ]
            )
            or "monitor"
        )

        return AgentProposal(
            agent_name=self.name,
            action=action_str,
            justification=justification,
            confidence=0.85,
            affected_components=congested_junctions[:3],
        )

    def can_accept_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> bool:
        # Traffic management accepts most proposals unless safety constraints are violated
        return len(proposal.constraints_violated) == 0 or all(
            c not in ["pedestrian_safety", "school_zone"]
            for c in proposal.constraints_violated
        )

    def object_to_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> str | None:
        return None
