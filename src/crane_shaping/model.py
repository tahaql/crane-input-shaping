"""Prescribed trolley acceleration and a damped planar pendulum."""
from dataclasses import dataclass
import math
import numpy as np
from scipy.integrate import solve_ivp


@dataclass(frozen=True)
class Parameters:
    length: float = 1.0
    gravity: float = 9.81
    damping: float = 0.02
    distance: float = 1.0
    acceleration: float = 1.0
    accel_time: float = 0.4

    def __post_init__(self):
        values = (self.length, self.gravity, self.damping, self.distance,
                  self.acceleration, self.accel_time)
        if not all(math.isfinite(v) for v in values):
            raise ValueError("Parameters must be finite")
        if min(self.length, self.gravity, self.distance, self.acceleration, self.accel_time) <= 0:
            raise ValueError("Physical scales must be positive")
        if not 0 <= self.damping < 1:
            raise ValueError("Damping ratio must be in [0, 1)")
        if self.distance < self.acceleration * self.accel_time**2:
            raise ValueError("Distance too short for the specified trapezoid")

    @property
    def omega(self):
        return math.sqrt(self.gravity / self.length)

    @property
    def move_time(self):
        return self.distance / (self.acceleration * self.accel_time) + self.accel_time


def shaper(kind, omega, damping):
    """Return impulse weights and delays in seconds for an underdamped mode."""
    if not math.isfinite(omega) or omega <= 0 or not 0 <= damping < 1:
        raise ValueError("Require omega > 0 and 0 <= damping < 1")
    if kind == "none":
        return np.array([1.0]), np.array([0.0])
    wd = omega * math.sqrt(1 - damping**2)
    delay = math.pi / wd
    k = math.exp(-damping * omega * delay)
    if kind == "zv":
        return np.array([1, k]) / (1 + k), np.array([0, delay])
    if kind == "zvd":
        return np.array([1, 2*k, k*k]) / (1+k)**2, np.array([0, delay, 2*delay])
    raise ValueError("Unknown shaper")


def pulses(p, weights, delays):
    """List of (start, end, acceleration) for shifted rectangular pulses."""
    ta = p.accel_time
    end = p.move_time
    return [(float(d), float(d+ta), float(w*p.acceleration))
            for w, d in zip(weights, delays)] + [
                (float(d+end-ta), float(d+end), float(-w*p.acceleration))
                for w, d in zip(weights, delays)]


def simulate(p, kind="none", design_length=None, dt=0.005, tail=2.0):
    """Simulate nonlinear sway. tail is the post-command time in natural periods.

    Integrate separately between acceleration discontinuities. Trolley position
    and velocity are integrated analytically from each rectangular pulse.
    """
    if not math.isfinite(dt) or dt <= 0 or not math.isfinite(tail) or tail < 0:
        raise ValueError("dt must be positive and tail nonnegative")
    length = p.length if design_length is None else design_length
    if not math.isfinite(length) or length <= 0:
        raise ValueError("Design length must be positive")
    weights, delays = shaper(kind, math.sqrt(p.gravity / length), p.damping)
    commands = pulses(p, weights, delays)
    finish = p.move_time + float(delays[-1])
    horizon = finish + tail * 2 * math.pi / p.omega
    events = sorted(set([0.0, finish, horizon] + [v for a,b,_ in commands for v in (a,b)]))
    t = np.unique(np.concatenate([np.arange(0, horizon, dt), events, [finish, horizon]]))
    angle = np.zeros_like(t)
    rate = np.zeros_like(t)
    state = np.zeros(2)
    for left, right in zip(events[:-1], events[1:]):
        if right <= left:
            continue
        mid = (left + right) / 2
        a = sum(v for start, end, v in commands if start <= mid < end)
        def rhs(_, y):
            return [y[1], -(p.gravity * math.sin(y[0]) + a * math.cos(y[0])) / p.length
                    - 2 * p.damping * p.omega * y[1]]
        sol = solve_ivp(rhs, (left, right), state, dense_output=True,
                        rtol=1e-9, atol=1e-11)
        if not sol.success:
            raise RuntimeError(sol.message)
        mask = (t >= left) & (t <= right)
        angle[mask], rate[mask] = sol.sol(t[mask])
        state = sol.y[:, -1]
    x = np.zeros_like(t)
    velocity = np.zeros_like(t)
    accel = np.zeros_like(t)
    for start, end, value in commands:
        elapsed = np.maximum(t-start, 0)
        after = np.maximum(t-end, 0)
        x += 0.5 * value * (elapsed**2 - after**2)
        velocity += value * (elapsed-after)
        accel += value * ((t >= start).astype(float) - (t >= end).astype(float))
    i = int(np.argmin(abs(t-finish)))
    wd = p.omega * math.sqrt(1-p.damping**2)
    # Equivalent linear-mode envelope at command completion, in radians.
    residual = math.hypot(angle[i], (rate[i]+p.damping*p.omega*angle[i])/wd)
    return dict(t=t, x=x, velocity=velocity, accel=accel, angle=angle, rate=rate,
                finish=finish, residual=residual, weights=weights, delays=delays)
