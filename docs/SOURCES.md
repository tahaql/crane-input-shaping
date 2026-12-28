# Sources and provenance

The workspace's `sources/` directory was empty when this project was built.
No personal control-course attachments were available for extraction.
The equations and explanations in this repository are independently written
for this simulation. The following public materials are reading references.

## Control course

- [MIT OCW 16.30 Feedback Control Systems, Fall 2010 — lecture notes](https://ocw.mit.edu/courses/16-30-feedback-control-systems-fall-2010/pages/lecture-notes/)
  Lectures 5–7 cover state-space representations, 3–4 frequency response,
  11–12 state feedback and pole placement, and 21–22 nonlinear systems.
  These topics motivate the model and feedback discussion.
- [MIT OCW — Feedback Control System Design](https://ocw.mit.edu/courses/2-017j-design-of-electromechanical-robotic-systems-fall-2009/resources/mit2_017jf09_control/)
  A robotics-oriented reference for open and closed loop systems and state space.
- [Input shaping review](https://www.ieee-jas.net/en/article/doi/10.1109/JAS.2024.124431)
  Background on ZV and ZVD shapers.
- [Zaber input shaper types](https://github.com/zabertech/zaber-examples/blob/main/examples/motion_input_shaping/input_shaper_types.md)
  Practical reference for impulse weights, frequency mismatch and move-time cost.

No external lecture PDFs are bundled. Follow the links for the original
materials and their respective reuse terms.

## Robotics software guidance

The relevant guidance was consulted from
[robotics-agent-skills](https://github.com/arpitg1304/robotics-agent-skills).
The [testing skill](https://github.com/arpitg1304/robotics-agent-skills/blob/main/skills/robotics-testing/SKILL.md)
informed deterministic unit and simulation checks, including endpoint and
frequency-mismatch tests. The
[software principles skill](https://github.com/arpitg1304/robotics-agent-skills/blob/main/skills/robotics-software-principles/SKILL.md)
informed separation of model, feedback and output generation. No global
installation or simulator framework is required. No skill code is vendored.
