"""Illustrative PD position servo with an acceleration lag and saturation."""
import math
import numpy as np
from scipy.integrate import solve_ivp
from .model import pulses, shaper


def simulate_servo(p, kind="zvd", design_length=None, kp=16.0, kd=8.0,
                   lag=0.08, limit=2.0, dt=0.005):
    """Track a shaped reference with a simplified acceleration actuator.

    The state is [x, velocity, angle, angular rate, actual acceleration].
    This is an acceleration-controlled surrogate, not a motor/force model.
    """
    if not all(math.isfinite(v) and v > 0 for v in (kp, kd, lag, limit, dt)):
        raise ValueError("Servo parameters must be finite and positive")
    length = p.length if design_length is None else design_length
    if not math.isfinite(length) or length <= 0:
        raise ValueError("Design length must be positive")
    weights, delays = shaper(kind, math.sqrt(p.gravity / length), p.damping)
    commands = pulses(p, weights, delays)
    finish = p.move_time + float(delays[-1])
    horizon = finish + 4 * math.pi / p.omega
    events = sorted(set([0., finish, horizon] + [v for a,b,_ in commands for v in (a,b)]))
    t = np.unique(np.concatenate([np.arange(0, horizon, dt), events]))
    states = np.zeros((5, len(t)))
    state = np.zeros(5)

    def reference(time):
        x = v = 0.0
        for start, end, a in commands:
            e, f = max(time-start, 0), max(time-end, 0)
            x += a * (e*e-f*f) / 2
            v += a * (e-f)
        return x, v

    for left, right in zip(events[:-1], events[1:]):
        mid = (left+right)/2
        a_ref = sum(a for start,end,a in commands if start <= mid < end)
        def rhs(time, y):
            x, v, theta, rate, actual_a = y
            xr, vr = reference(time)
            request = np.clip(a_ref + kp*(xr-x) + kd*(vr-v), -limit, limit)
            return [v, actual_a, rate,
                    -(p.gravity*math.sin(theta)+actual_a*math.cos(theta))/p.length
                    - 2*p.damping*p.omega*rate, (request-actual_a)/lag]
        sol = solve_ivp(rhs, (left,right), state, dense_output=True, rtol=1e-8, atol=1e-10)
        if not sol.success:
            raise RuntimeError(sol.message)
        mask = (t >= left) & (t <= right)
        states[:, mask] = sol.sol(t[mask])
        state = sol.y[:, -1]
    ref = np.array([reference(time) for time in t])
    return {"t": t, "x": states[0], "velocity": states[1], "angle": states[2],
            "rate": states[3], "accel": states[4], "reference": ref[:,0], "finish": finish}
