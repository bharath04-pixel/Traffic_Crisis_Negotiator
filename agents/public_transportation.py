"""Public Transportation Agent for the Traffic Crisis Negotiator system."""

from typing import Any

from .base_agent import AgentProposal, BaseAgent, NegotiationContext


class PublicTransportationAgent(BaseAgent):
    """Agent responsible for protecting the reliability of buses and public transport."""

    @property
    def agent_type(self) -> str:
        return "public_transportation"

    def analyze_situation(self, context: NegotiationContext) -> AgentProposal:
        situation = context.situation
        network_state = context.network_state

        # Find affected bus routes
        affected_routes = []
        buses = situation.get("affected_buses", [])

        for bus in buses:
            route = bus.get("route", "")
            delay_minutes = bus.get("estimated_delay", 0)
            is_critical = bus.get("is_critical", False)

            # Check if proposed changes would affect this route
            route_impact = self._calculate_route_impact(route, network_state)

            affected_routes.append(
                {
                    "route": route,
                    "delay": delay_minutes,
                    "critical": is_critical,
                    "impact": route_impact,
                }
            )

        # Recommend route changes that minimize disruption
        alternatives = self._suggest_alternatives(affected_routes, network_state)

        justification = (
            f"Protecting {len(affected_routes)} affected bus route(s). "
            + f"Total estimated delay: {sum(r['delay'] for r in affected_routes)} minutes. "
            + f"Alternative routes: {len(alternatives)} options identified."
        )

        return AgentProposal(
            agent_name=self.name,
            action="protect_public_transit",
            justification=justification,
            confidence=0.88,
            affected_components=[f"route_{r['route']}" for r in affected_routes[:3]],
            evidence={"affected_routes": affected_routes, "alternatives": alternatives},
        )

    def _calculate_route_impact(
        self, route: str, network_state: dict[str, Any]
    ) -> dict[str, Any]:
        """Calculate impact of changes on a specific bus route."""
        roads = network_state.get("roads", {})

        # Check if route roads are affected by incident
        route_roads = route.split("→") if "→" in route else [route]

        impact = {
            "total_delay": 0,
            "roads_affected": [],
            "can_divert": True,
        }

        for road in route_roads:
            road_data = roads.get(road, {})
            if road_data.get("blocked", False):
                impact["can_divert"] = False
                impact["roads_affected"].append(road)
            elif road_data.get("congestion_level", 0) > 70:
                impact["total_delay"] += 10  # minutes delay
                impact["roads_affected"].append(road)

        return impact

    def _suggest_alternatives(
        self, affected_routes: list[dict], network_state: dict[str, Any]
    ) -> list[dict]:
        """Suggest alternative routes for affected buses."""
        alternatives = []
        roads = network_state.get("roads", {})

        # Simple alternative suggestion - in production would use sophisticated routing
        for route_info in affected_routes:
            if route_info["impact"]["can_divert"]:
                # Find alternate roads not affected
                for road_id, road_data in roads.items():
                    if (
                        not road_data.get("blocked", False)
                        and road_data.get("congestion_level", 0) < 50
                        and road_id not in route_info.get("roads_affected", [])
                    ):
                        alternatives.append(
                            {
                                "road": road_id,
                                "estimated_delay": road_data.get("base_delay", 5),
                                "viability": (
                                    "high"
                                    if road_data.get("congestion_level", 0) < 30
                                    else "medium"
                                ),
                            }
                        )
                        break

        return alternatives[:5]  # Top 5 alternatives

    def can_accept_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> bool:
        # Public transport accepts proposals that don't cause excessive delay
        violated = proposal.constraints_violated
        return not any(
            "excessive_delay" in str(c).lower() or "bus_delay" in str(c).lower()
            for c in violated
        )

    def object_to_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> str | None:
        # Public transport objects to proposals that create excessive bus delay
        objections = []
        action_str = proposal.action.lower()

        if "divert" in action_str or "redistribute" in action_str:
            for bus_info in context.situation.get("affected_buses", []):
                if bus_info.get("estimated_delay", 0) > 10:
                    objections.append("bus_diversion_through_congested_route")
                    break

        return "; ".join(objections) if objections else None
