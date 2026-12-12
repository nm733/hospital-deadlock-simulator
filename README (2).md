# 🏥 Smart Hospital OS Simulator: Deadlock Module

![Python](https://img.shields.io/badge/Python-3.7%2B-017F70)
![Dependencies](https://img.shields.io/badge/dependencies-none-E33E88)
![Project](https://img.shields.io/badge/Operating%20Systems-course%20project-017F70)

A terminal program that shows how a deadlock can happen between two hospital processes, **B1** and **B2**, then solves the same case with four methods and recommends the best one.

## The problem

B1 holds one resource and asks for another that B2 already holds, while B2 asks for B1's. Neither can continue.

```mermaid
graph LR
    B1((B1)) -- waits for --> B2((B2))
    B2 -- waits for --> B1
```

## Features

- **Any resources:** use the default list or type your own.
- **Four solutions** run on the same inputs.
- **Comparison table** with waiting and turnaround times.
- **Explained recommendation** that changes with the inputs.
- **Input checking** with a clear message when the case is not a deadlock.

## Solutions compared

| Method | Idea |
|---|---|
| Prevention (lock ordering) | Everyone requests resources in the same order |
| Avoidance (resource-allocation graph) | Deny a request that would create a cycle |
| Avoidance (Banker's algorithm) | Deny a request that leads to an unsafe state |
| Detection and recovery | Find the cycle, then preempt one process |

The best method is chosen by:

1. Shortest waiting time for the most urgent patient.
2. Then, lowest average waiting time.
3. Then, the cheapest method to run.

## Getting started

```bash
python deadlock_hospital.py
```

Run the built-in tests:

```bash
python -c "import deadlock_hospital as d; d.run_tests()"
```

## Example

Type this resource list: `surgeon, blood unit, ct scanner, ambulance`

| Input | B1 | B2 |
|---|---|---|
| Arrival time | 1 | 3 |
| Burst (hold time) | 5 | 2 |
| Priority (1 = Emergency) | 4 | 1 |
| Holds first | 4 (ambulance) | 2 (blood unit) |
| Requests next | 2 (blood unit) | 4 (ambulance) |

Result:

| Method | B2 wait | Avg waiting | Avg turnaround |
|---|---|---|---|
| Prevention | 5 | 3.50 | 7.00 |
| Allocation graph | 5 | 3.50 | 7.00 |
| Banker's algorithm | 5 | 3.50 | 7.00 |
| **Detection and recovery** ★ | **0** | **2.00** | **5.50** |

## Assumptions and limits

- Time is simulated (no real threads), so results are repeatable.
- The model has two processes, two resources each, and one instance of every resource.
- The earlier process keeps its first resource until the other arrives.
- Preemption is safe here only because the preempted process has not started treatment.

## Project structure

```
├── deadlock_hospital.py   # Simulator, algorithms and tests
└── README.md
```
