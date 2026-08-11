"""Incident Management Agent for the Traffic Crisis Negotiator system."""

from .base_agent import BaseAgent, AgentProposal, NegotiationContext
from typing import Any, Dict, List, Optional


class IncidentManagementAgent(BaseAgent):
    """Agent responsible for detecting, classifying, and communicating incidents."""
    
    @property
    def agent_type(self) -> str:
        return "incident_management"
    
    def analyze_situation(self, context: NegotiationContext) -> AgentProposal:
        situation = context.situation
        network_state = context.network_state
        
        # Detect incidents from sensors and cameras
        detected_incidents = situation.get("detected_incidents", [])
        
        incidents = []
        for inc in detected_incidents:
            incident_type = inc.get("type", "unknown")
            location = inc.get("location", "")
            severity = inc.get("severity", "low")
            reported_time = inc.get("reported_time", "")
            affected_roads = inc.get("affected_roads", [])
            estimated_clearance = inc.get("estimated_clearance", "unknown")
            
            # Classify and estimate impact
            classification = self._classify_incident(incident_type)
            impact_area = self._estimate_impact_area(location, affected_roads, network_state)
            
            incidents.append({
                "id": inc.get("id", ""),
                "type": incident_type,
                "classification": classification,
                "location": location,
                "severity": severity,
                "affected_roads": affected_roads,
                "estimated_clearance": estimated_clearance,
                "impact_area": impact_area,
            })
        
        # Communicate structured incident information
        summary = self._generate_incident_summary(incidents)
        
        affected_roads = sorted({road for incident in incidents for road in incident["affected_roads"]})
        justification = f"Detected {len(incidents)} incident(s). " + \
            f"{summary}. " + \
            f"Roads directly affected: {', '.join(affected_roads) or 'none'}"
        
        return AgentProposal(
            agent_name=self.name,
            action="incident_detected",
            justification=justification,
            confidence=0.92,
            affected_components=[f"incident_{i['id']}" for i in incidents[:5]],
            evidence={"incidents": incidents},
        )
    
    def _classify_incident(self, incident_type: str) -> str:
        """Classify the type of incident."""
        classification_map = {
            "accident": "vehicle_accident",
            "construction": "road_construction",
            "flood": "flooded_road",
            "broken_down": "broken_down_vehicle",
            "closure": "road_closure",
            "crowd": "unexpected_crowd",
        }
        return classification_map.get(incident_type, "other")
    
    def _estimate_impact_area(self, location: str, affected_roads: List[str], 
                              network_state: Dict[str, Any]) -> str:
        """Estimate the area affected by the incident."""
        junctions = network_state.get("junctions", {})
        roads = network_state.get("roads", {})
        
        # Count how many junctions and roads are impacted
        impacted_junctions = set()
        impacted_roads_count = len(affected_roads)
        
        for road in affected_roads:
            if road in roads:
                # Find connected junctions
                for j_id, j_data in junctions.items():
                    j_roads = j_data.get("connected_roads", [])
                    if road in j_roads:
                        impacted_junctions.add(j_id)
        
        total_impacted = len(impacted_junctions) + impacted_roads_count
        
        if total_impacted > 5:
            return "wide_area"
        elif total_impacted > 2:
            return "corridor"
        else:
            return "point"
    
    def _generate_incident_summary(self, incidents: List[Dict]) -> str:
        """Generate a human-readable summary of incidents."""
        if not incidents:
            return "No incidents detected"
        
        summaries = []
        for inc in incidents:
            type_name = inc["classification"]
            location = inc["location"]
            severity = inc["severity"]
            roads = inc["affected_roads"]
            summaries.append(f"{type_name} at {location} (severity: {severity}, roads: {', '.join(roads)})")
        
        return "; ".join(summaries)
    
    def can_accept_proposal(self, proposal: AgentProposal, context: NegotiationContext) -> bool:
        # Incident management accepts proposals that don't worsen the incident situation
        violated = proposal.constraints_violated
        return not any("worsen_incident" in str(c).lower() or "expand_affected_area" in str(c).lower()
                       for c in violated)
    
    def object_to_proposal(self, proposal: AgentProposal, context: NegotiationContext) -> Optional[str]:
        # Incident management objects to proposals that ignore incident details
        affected = proposal.affected_components
        objections = []
        
        for comp in affected:
            if "incident" in str(comp).lower() and "ignore" in str(comp).lower():
                objections.append("ignoring_detected_incident")
        
        return "; ".join(objections) if objections else None
