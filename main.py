"""Main application entry point for Traffic Crisis Negotiator."""

from agents import (
    CrisisCoordinator,
    EmergencyResponseAgent,
    IncidentManagementAgent,
    PedestrianSafetyAgent,
    PublicTransportationAgent,
    TrafficManagementAgent,
)
from agents.base_agent import NegotiationContext


def create_sample_context() -> NegotiationContext:
    """Create a sample negotiation context for demonstration."""
    network_state = {
        "junctions": {
            "J4": {
                "capacity": 100,
                "vehicle_count": 91,
                "connected_roads": ["Road_A", "Road_B", "Road_C"],
            },
            "J5": {
                "capacity": 100,
                "vehicle_count": 65,
                "connected_roads": ["Road_B", "Road_D"],
            },
            "J6": {
                "capacity": 100,
                "vehicle_count": 30,
                "connected_roads": ["Road_C", "Road_E"],
            },
        },
        "roads": {
            "Road_A": {
                "start": "J4",
                "end": "J5",
                "congestion_level": 85,
                "blocked": False,
                "base_delay": 5,
            },
            "Road_B": {
                "start": "J4",
                "end": "J6",
                "congestion_level": 70,
                "blocked": False,
                "base_delay": 8,
            },
            "Road_C": {
                "start": "J4",
                "end": "J5",
                "congestion_level": 40,
                "blocked": False,
                "base_delay": 3,
            },
            "Road_D": {
                "start": "J5",
                "end": "J6",
                "congestion_level": 20,
                "blocked": False,
                "base_delay": 2,
            },
        },
    }

    situation = {
        "emergency_vehicles": [
            {
                "type": "ambulance",
                "location": "J5",
                "destination": "J4",
                "urgency": "high",
            },
        ],
        "affected_buses": [
            {"route": "Road_B→J6", "estimated_delay": 15, "is_critical": False},
        ],
        "detected_incidents": [
            {
                "type": "accident",
                "location": "J4",
                "severity": "high",
                "affected_roads": ["Road_A"],
                "reported_time": "2024-01-15T08:45:00",
            },
        ],
        "monitored_crossings": [
            {
                "id": "Crossing_1",
                "type": "school_zone",
                "pedestrian_density": 80,
                "current_signal_phase": "green_for_vehicles",
            },
        ],
        "school_zones_active": [{"id": "School_Zone_1", "is_active": True}],
        "vulnerable_users": [
            {"type": "child", "location": "Crossing_1"},
            {"type": "elderly", "location": "Crossing_1"},
        ],
    }

    constraints = {
        "priorities": {
            "emergency_response": 0.30,
            "congestion_reduction": 0.25,
            "public_transit_priority": 0.20,
            "pedestrian_safety": 0.15,
            "environmental_impact": 0.10,
        },
        "hard_constraints": [
            "never_violate_emergency_access",
            "never_compromise_pedestrian_safety",
            "never_violate_school_zone",
        ],
    }

    return NegotiationContext(
        situation=situation,
        incident_info={"accident_at_J4": True},
        network_state=network_state,
        constraints=constraints,
    )


def main():
    """Run the Traffic Crisis Negotiator system."""
    print("=" * 70)
    print("TRAFFIC CRISIS NEGOTIATOR - Multi-Agent AI System")
    print("=" * 70)

    # Initialize all agents
    agents = [
        TrafficManagementAgent(name="Traffic_Management_Agent", priority=1.0),
        EmergencyResponseAgent(name="Emergency_Response_Agent", priority=1.1),
        PublicTransportationAgent(name="Public_Transportation_Agent", priority=1.0),
        IncidentManagementAgent(name="Incident_Management_Agent", priority=1.0),
        PedestrianSafetyAgent(name="Pedestrian_Safety_Agent", priority=1.2),
        CrisisCoordinator(name="Crisis_Coordinator_Agent", priority=1.3),
    ]

    # Create negotiation context
    context = create_sample_context()

    print("\n--- Situation Analysis ---")
    print("Incident: Accident at Junction J4")
    print("Emergency vehicle: Ambulance approaching J4")
    print("School zone: Active at Crossing_1")
    print("Affected buses: 1 route on Road_B")
    print()

    # Phase 1: Each agent analyzes the situation
    print("--- Agent Analysis ---")
    proposals = []

    for agent in agents[:-1]:  # Exclude coordinator for now
        proposal = agent.analyze_situation(context)
        proposals.append(proposal)
        print(f"\n{agent.name} ({agent.agent_type}):")
        print(f"  Action: {proposal.action}")
        print(f"  Justification: {proposal.justification}")
        if proposal.constraints_violated:
            print(f"  Constraints violated: {', '.join(proposal.constraints_violated)}")

    # Phase 2: Negotiation
    print("\n--- Negotiation Phase ---")
    print("Crisis Coordinator mediating between agents...")

    # Coordinator processes negotiations
    coordinator = agents[-1]
    final_plan = coordinator.negotiate_proposals(proposals, context, agents[:-1])

    print(f"\n{coordinator.name} (final decision):")
    print(f"  Selected Action: {final_plan.action}")
    print(f"  Justification: {final_plan.justification}")
    if final_plan.score > 0:
        print(f"  Confidence Score: {final_plan.score:.2f}")

    # Display simulation results if available
    if final_plan.simulation_results:
        print("\n--- What-If Simulation Results ---")
        for plan_id, result in final_plan.simulation_results.items():
            print(f"\n{plan_id}:")
            for metric, value in result.items():
                if metric != "action":
                    print(f"  {metric}: {value:.2f}")

    print("\n" + "=" * 70)
    print("System ready for real-time traffic crisis management.")
    print("=" * 70)


if __name__ == "__main__":
    main()
