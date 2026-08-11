# Traffic Crisis Negotiator

A prototype multi-agent AI system for autonomous traffic crisis management.

## Overview

This project models a traffic crisis response system as a negotiation between specialized agents:

- `TrafficManagementAgent` — monitors congestion and recommends signal timing changes
- `EmergencyResponseAgent` — prioritizes emergency vehicle routes and signal preemption
- `PublicTransportationAgent` — protects bus route reliability and minimizes transit delay
- `IncidentManagementAgent` — detects and classifies incidents, estimates impact
- `PedestrianSafetyAgent` — enforces pedestrian and school-zone safety constraints
- `CrisisCoordinator` — mediates proposals, runs what-if simulation, and selects the best plan

## Features

- Multi-agent proposal generation
- Inter-agent objection handling
- Simple what-if simulation
- Weighted plan scoring with safety penalties
- Example scenario in `main.py`

## Getting Started

### Requirements

- Python 3.11 or newer

### Run the demo

From the project folder:

```powershell
cd "c:\Users\gokul\Desktop\Agentic ai\Traffic_Crisis_Negotiator"
python main.py
```

### Run tests

```powershell
python -m unittest discover
```

## Project Structure

- `main.py` — entry point and demonstration scenario
- `agents/` — agent implementations and negotiation framework
- `tests/` — simple integration test

## Notes

This is a prototype with simplified simulation and hard-coded scenario data. It can be extended to use real traffic models, a dynamic negotiation engine, and a live dashboard.
