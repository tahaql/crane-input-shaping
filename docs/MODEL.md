# Model and shaper derivation

## Coordinates and assumptions

Let x be trolley position, l the constant cable length, and theta the angle
from downward vertical, positive toward +x. The payload coordinates are
(x + l sin(theta), -l cos(theta)). The trolley acceleration a = x'' is
prescribed in the primary experiment. The pendulum is planar and the load
is a point mass. The cable is assumed taut.

Tangential acceleration balance gives

    theta'' + (g/l) sin(theta) = -(a/l) cos(theta).

We add the phenomenological damping term 2*zeta*omega_n*theta', where
omega_n = sqrt(g/l). The resulting model is integrated with adaptive RK45
using separate intervals at every acceleration discontinuity. Trolley
position and velocity are integrated analytically from rectangular pulses.

## Linearization

For small theta and small excitation, sin(theta) ≈ theta and
a*cos(theta) ≈ a. The linear model is

    theta'' + 2*zeta*omega_n*theta' + omega_n²*theta = -a/l.

With state [theta, theta'] and input a, A = [[0, 1],
[-omega_n², -2*zeta*omega_n]] and B = [0, -1/l]^T.
The transfer function is -(1/l)/(s² + 2*zeta*omega_n*s + omega_n²).
The nonlinear simulation is not expected to cancel exactly.

## Input shaping

For 0 <= zeta < 1 define wd = omega_n*sqrt(1-zeta²),
T = pi/wd, and K = exp(-zeta*omega_n*T).

- ZV weights are [1, K]/(1+K) at times [0, T].
- ZVD weights are [1, 2K, K²]/(1+K)² at times [0, T, 2T].

The shaped acceleration is the weighted sum of delayed copies of the
unshaped acceleration. The weights sum to one, preserving final displacement
for the rest-to-rest command. The linear modal response cancels at the
nominal poles. ZVD repeats the cancellation factor and improves local
robustness to frequency error at the cost of a longer command.

The unshaped profile accelerates for ta, cruises, then decelerates for ta.
Its duration is D/(a*ta) + ta, requiring D >= a*ta².

## Metrics

At command completion, the reported envelope is

    sqrt(theta² + ((theta' + zeta*omega_n*theta)/wd)²)

It is an equivalent linear-mode amplitude computed from the nonlinear state.
The reduction is 100*(1 - shaped_residual/unshaped_residual). Comparisons use
each command's own end time. The sweep varies actual frequency from 0.7 to
1.3 times design frequency by changing actual cable length.

## Feedback example

The servo tracks a shaped position reference xr and velocity vr:

    request = clip(ar + Kp*(xr-x) + Kd*(vr-v), -limit, limit)
    acceleration' = (request - acceleration)/lag
    x' = v
    v' = acceleration

The default Kp is 16 s^-2, Kd is 8 s^-1, lag is 0.08 s and the acceleration
request limit is 2 m/s². Pendulum dynamics use the actual acceleration.
The servo is an illustrative acceleration actuator. Its output can continue
settling after the reference ends, so the servo report gives instantaneous
sway and position error at reference completion, not the primary envelope.
