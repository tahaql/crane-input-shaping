# Single-axis crane · Input shaping

A reproducible robotics and control simulation comparing unshaped, ZV and ZVD
commands for a translating trolley carrying a suspended load. Includes a
nonlinear pendulum model, a frequency-mismatch study and a separate PD servo
example with actuator lag and saturation.

## Quick start

Python 3.10 or newer is required. From this directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
crane-shaping --output results
python -m crane_shaping.servo_demo
python -m crane_shaping.report
```

The generated `results/` directory already contains example outputs. Running
the commands regenerates them. No MATLAB, ROS or physical hardware is required.
For a different cable length:

```sh
crane-shaping --length 1.5 --distance 1.0 --acceleration 1.0 --output results_1p5m
```

## Results

Default parameters are a 1 m cable, 1 m move, 1 m/s² acceleration,
0.4 s acceleration phase and damping ratio 0.02. The trolley follows an
ideal prescribed acceleration in the main experiment. Rounded results:

| Command | Duration (s) | Residual envelope (deg) |
|---|---:|---:|
| Unshaped | 2.900 | 8.750 |
| ZV | 3.903 | 0.00252 |
| ZVD | 4.906 | 0.000183 |

The residual is a linear-mode envelope estimated from the nonlinear state at
each command's own completion time. These are simulation results with exact
nominal parameters, zero initial sway and no external disturbances. They do
not establish hardware performance. See [the report](results/REPORT.md),
[frequency sensitivity](results/sensitivity.png) and
[servo example](results/servo/servo.png) and
[portfolio PDF](results/portfolio-report.pdf).

![Position, acceleration and sway](results/comparison.png)

## راهنمای پروژه به فارسی

| موضوع | فایل |
|---|---|
| ساختار و جریان داده | [ساختار](docs/01_STRUCTURE_FA.md) |
| تصمیم‌های طراحی | [طراحی](docs/02_DESIGN_FA.md) |
| مراحل پیاده‌سازی | [پیاده‌سازی](docs/03_IMPLEMENTATION_FA.md) |
| ابزارها، کاربرد و دلیل انتخاب | [ابزارها](docs/04_TOOLS_FA.md) |
| دستورهای اجرا | [دستورها](docs/05_COMMANDS_FA.md) |
| معادلات و مدل‌سازی | [مدل‌سازی](docs/06_MODELING_FA.md) |
| بهینه‌سازی و مصالحه‌ها | [بهینه‌سازی](docs/07_OPTIMIZATION_FA.md) |
| آزمون و ارائه | [اعتبارسنجی](docs/08_VALIDATION_FA.md) |

## Project layout

- `src/crane_shaping/model.py` contains the pendulum dynamics, shapers and simulation.
- `src/crane_shaping/feedback.py` contains the lagged PD position servo.
- `src/crane_shaping/cli.py` generates traces, plots and sensitivity results.
- `tests/` checks shaper cancellation, endpoints, parameter validation and servo behavior.
- [Model derivation](docs/MODEL.md) documents equations and assumptions.
- [Control course mapping](docs/CONTROL_NOTES_FA.md) connects course topics to the code.
- [Sources and provenance](docs/SOURCES.md) identifies public references and missing attachments.
- [Portfolio notes](docs/PORTFOLIO.md) provides accurate CV wording and discussion points.

## Experiment design

The main model commands acceleration directly and isolates input shaping.
The separate servo example tracks the shaped position reference with PD
feedback and acceleration feedforward. It includes a first-order actuator
lag and command saturation. It is not a force-driven crane or a model of
motor electrical dynamics.

The sensitivity sweep changes the actual cable length while keeping the
shaper designed for the nominal length. ZVD adds command duration in exchange
for reduced sensitivity near the design frequency. Inspect the full sweep
before drawing conclusions for larger errors.

## Scope

Planar motion, fixed cable length, point payload, prescribed trolley
acceleration, and phenomenological angular damping are assumed. Cable slack,
structural flexibility, friction, motor torque limits and sensor noise are
excluded. The servo example does not model trolley–payload force coupling.
This is an offline educational simulation, not a hardware controller.

## فارسی

هدف پروژه مقایسهٔ نوسان بار در حرکت معمولی و فرمان‌های ZV و ZVD است.
برای شروع، دستورهای بالا را اجرا کن و سپس نمودارهای پوشهٔ `results` را ببین.
توضیح مباحث کنترل در [یادداشت فارسی](docs/CONTROL_NOTES_FA.md) آمده است.
ضمیمهٔ شخصی درس کنترل در پوشهٔ پروژه موجود نبود. منابع عمومی و حدود
استفاده از آن‌ها در [فهرست منابع](docs/SOURCES.md) مشخص شده‌اند.
