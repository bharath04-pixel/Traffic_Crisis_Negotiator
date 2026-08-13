"""Pedestrian and Safety Agent for the Traffic Crisis Negotiator system."""

from .base_agent import AgentProposal, BaseAgent, NegotiationContext


class PedestrianSafetyAgent(BaseAgent):
    """Agent responsible for introducing hard safety constraints and protecting vulnerable road users."""

    @property
    def agent_type(self) -> str:
        return "pedestrian_safety"

    def analyze_situation(self, context: NegotiationContext) -> AgentProposal:
        situation = context.situation

        # Check monitored crossings and vulnerable road users
        crossings = situation.get("monitored_crossings", [])
        school_zones = situation.get("school_zones_active", [])
        vulnerable_users = situation.get("vulnerable_users", [])

        safety_violations = []
        recommendations = []

        # Check each crossing for safety
        for crossing in crossings:
            current_phase = crossing.get("current_signal_phase", "unknown")
            pedestrian_density = crossing.get("pedestrian_density", 0)

            # Check if current proposals would violate safety
            if pedestrian_density > 70 and current_phase == "green_for_vehicles":
                safety_violations.append(
                    {
                        "location": crossing.get("id", ""),
                        "issue": "high_pedestrian_density_during_vehicle_green",
                        "risk_level": "high",
                    }
                )

            # Recommend safety measures
            recommendations.append(
                {
                    "type": "safety_constraint",
                    "target": crossing.get("id", ""),
                    "action": "pedestrian_protection_active",
                    "parameter": f"density_{pedestrian_density}",
                }
            )

        # Check school zones
        for zone in school_zones:
            is_active = zone.get("is_active", False)
            if is_active:
                # School zone active - extra safety required
                safety_violations.append(
                    {
                        "location": zone.get("id", ""),
                        "issue": "school_zone_active_violation_risk",
                        "risk_level": "critical",
                    }
                )

        # Check vulnerable users
        for user in vulnerable_users:
            user_type = user.get("type", "unknown")
            location = user.get("location", "")
            if user_type in ["child", "elderly", "differently_abled"]:
                # These users get extra protection
                recommendations.append(
                    {
                        "type": "vulnerable_user_protection",
                        "target": location,
                        "action": f"enhanced_safety_{user_type}",
                    }
                )

        hard_constraints_violated = (
            len(
                [
                    v
                    for v in safety_violations
                    if v.get("risk_level") in ["critical", "high"]
                ]
            )
            > 0
        )

        justification = (
            f"Monitoring {len(crossings)} crossing(s), {len(school_zones)} school zone(s), "
            + f"{len(vulnerable_users)} vulnerable user(s). "
            + f"Hard constraints violated: {hard_constraints_violated}. "
            + f"Safety recommendations: {len(recommendations)}."
        )

        # Determine if this is a hard constraint violation
        is_hard_constraint = hard_constraints_violated

        return AgentProposal(
            agent_name=self.name,
            action="safety_assessment",
            justification=justification,
            confidence=0.97,
            affected_components=[v["location"] for v in safety_violations],
            constraints_violated=[
                v["issue"]
                for v in safety_violations
                if v.get("risk_level") in ["critical", "high"]
            ],
            evidence={
                "crossings": crossings,
                "school_zones": school_zones,
                "vulnerable_users": vulnerable_users,
            },
            is_hard_constraint=is_hard_constraint,
        )

    def can_accept_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> bool:
        # Safety agent is strict - rejects any proposal that violates hard constraints
        # Check the is_hard_constraint flag from the proposal
        hard_constraints = getattr(proposal, "is_hard_constraint", False) or any(
            "critical" in str(c).lower() or "high" in str(c).lower()
            for c in proposal.constraints_violated
        )

        # If hard constraints are violated, reject outright
        if hard_constraints:
            return False

        # For soft constraints, we can still accept but with reduced confidence
        return len(proposal.constraints_violated) == 0 or all(
            "soft" in str(c).lower() for c in proposal.constraints_violated
        )

    def object_to_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> str | None:
        # Safety agent objects to any proposal that would risk pedestrians or active school zones
        objections = []
        action_str = proposal.action.lower()
        crossings = context.situation.get("monitored_crossings", [])
        school_zones = context.situation.get("school_zones_active", [])

        if any(zone.get("is_active", False) for zone in school_zones) and (
            "road_c" in action_str
            or "divert" in action_str
            or "redistribute" in action_str
        ):
            objections.append("violating_school_zone_safety")

        for crossing in crossings:
            density = crossing.get("pedestrian_density", 0)
            if density > 70 and "vehicle" in action_str:
                objections.append("compromising_pedestrian_safety")

        if any(
            "vulnerable" in str(comp).lower() for comp in proposal.affected_components
        ):
            objections.append("elevating_vulnerable_user_risk")

        return "; ".join(objections) if objections else None
