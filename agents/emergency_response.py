"""Emergency Response Agent for the Traffic Crisis Negotiator system."""

import heapq
from typing import Any

from .base_agent import AgentProposal, BaseAgent, NegotiationContext


class EmergencyResponseAgent(BaseAgent):
    """Agent responsible for the safe, fast passage of emergency vehicles."""

    @property
    def agent_type(self) -> str:
        return "emergency_response"

    def analyze_situation(self, context: NegotiationContext) -> AgentProposal:
        situation = context.situation
        network_state = context.network_state

        # Detect approaching emergency vehicles
        emergency_vehicles = situation.get("emergency_vehicles", [])
        emergency_actions = []

        for ev in emergency_vehicles:
            vehicle_type = ev.get("type", "unknown")
            current_location = ev.get("location", "")
            destination = ev.get("destination", "")

            # Find best route and signal pre-emption
            route_recommendations = self._calculate_emergency_route(
                current_location, destination, network_state
            )

            emergency_actions.append(
                {
                    "type": "emergency_priority",
                    "vehicle": vehicle_type,
                    "route": route_recommendations,
                    "signal_preemption": True,
                }
            )

        justification = (
            f"Detected {len(emergency_vehicles)} emergency vehicle(s). "
            + "Priority corridor recommended for all approaching vehicles."
        )

        return AgentProposal(
            agent_name=self.name,
            action="emergency_priority_actions",
            justification=justification,
            confidence=0.95,
            affected_components=[
                f"emergency_{i}" for i in range(len(emergency_vehicles))
            ],
            evidence={"emergency_vehicles": emergency_vehicles},
        )

    def _calculate_emergency_route(
        self, start: str, destination: str, network_state: dict[str, Any]
    ) -> dict[str, Any]:
        """Calculate the fastest safe route for an emergency vehicle."""
        # Simplified route calculation - in production would use Dijkstra/A*
        junctions = network_state.get("junctions", {})
        roads = network_state.get("roads", {})

        graph = {}
        for road_id, road in roads.items():
            if road.get("blocked", False):
                continue
            source, target = road.get("start"), road.get("end")
            if not source or not target:
                continue
            cost = road.get("base_delay", 5) + road.get("congestion_level", 0) / 100
            graph.setdefault(source, []).append((target, road_id, cost))
            graph.setdefault(target, []).append((source, road_id, cost))

        queue = [(0.0, start, [start], [])]
        visited = set()
        route = None
        while queue:
            total_delay, current, junction_path, road_path = heapq.heappop(queue)
            if current in visited:
                continue
            visited.add(current)
            if current == destination:
                route = (total_delay, junction_path, road_path)
                break
            for next_junction, road_id, cost in graph.get(current, []):
                if next_junction not in visited:
                    heapq.heappush(
                        queue,
                        (
                            total_delay + cost,
                            next_junction,
                            junction_path + [next_junction],
                            road_path + [road_id],
                        ),
                    )

        if route:
            total_delay, junction_path, road_path = route
        else:
            total_delay, junction_path, road_path = 0, [start], []

        return {
            "path": junction_path,
            "roads": road_path,
            "estimated_time": round(total_delay, 1),
            "signal_preemption_points": [p for p in junction_path if p in junctions],
        }

    def can_accept_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> bool:
        # Emergency response only rejects if it would compromise emergency access
        violated = proposal.constraints_violated
        return not any(
            "emergency_access" in str(c).lower()
            or "emergency_vehicle" in str(c).lower()
            for c in violated
        )

    def object_to_proposal(
        self, proposal: AgentProposal, context: NegotiationContext
    ) -> str | None:
        # Emergency vehicle routes can be objected to by safety and public transport agents
        affected = proposal.affected_components
        objections = []

        # Check if proposal routes emergency vehicle through school zone or blocked road
        for comp in affected:
            if "school_zone" in str(comp).lower():
                objections.append("emergency_route_through_school_zone")
            if "blocked" in str(comp).lower():
                objections.append("emergency_route_through_blocked_road")

        return "; ".join(objections) if objections else None
