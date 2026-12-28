# Portfolio presentation

## Suggested CV entry

**Single-axis crane input shaping — Python, SciPy, NumPy, Matplotlib**

- Modeled nonlinear payload sway and compared unshaped, ZV and ZVD commands.
- Evaluated residual sway, move duration and sensitivity to cable-length error.
- Implemented a lagged PD position servo and automated tests.

For the default idealized simulation, ZVD reduced the estimated residual
envelope from 8.75° to 0.000183° while extending the command from 2.90 s to
4.91 s. Report this explicitly as a nominal simulation result. It is not
measured hardware performance.

## 90-second walkthrough

1. Show `results/comparison.png` and explain the move-time tradeoff.
2. Show `results/sensitivity.png` and explain why ZVD tolerates small
   frequency errors better near the design point.
3. Show `results/servo/servo.png` and distinguish reference shaping from
   position feedback.
4. Explain the assumptions and propose a next experiment with measured
   damping, encoder data and a camera-based sway estimate.

## Technical questions to prepare

- Why does the half-period delay cancel the linear mode?
- What changes when the cable length varies during motion?
- Why does an acceleration-command model omit trolley–payload force coupling?
- How would you measure residual sway and compare trials fairly?
- What actuator limits and sensor delays would matter on a real prototype?

This is an independent portfolio simulation. Do not claim university team
membership, competition results, or physical validation unless you have them.
