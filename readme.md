# Assignment 2 – Hospital Simulation (SimPy)

This project simulates the flow of patients through a small hospital system using **SimPy**.  
Each patient goes through three sequential stages:

1. **Preparation Room**
2. **Operating Room**
3. **Recovery Room**

The model is fully process-based: every patient is represented as a process that waits for resources, receives service, and then moves to the next stage.

---

## Features

- Exponential interarrival and service times  
- Three service pools:
  - `NUM_PREPARATION` preparation rooms  
  - `NUM_OPERATION` operating rooms  
  - `NUM_RECOVERY` recovery rooms  
- Automatic queue handling via SimPy resources  
- Monitoring of:
  - entrance queue length (preparation queue)
  - operating room utilisation
- Statistics collected:
  - waiting times (prep, operation, recovery)
  - total time in the system (sojourn time)
  - number of arrivals and departures

---

## How to Run

Make sure SimPy is installed:

```bash
pip install simpy
