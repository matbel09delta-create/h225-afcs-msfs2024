# H225 4-Axis AFCS (MSFS 2024)

External 4-axis autopilot prototype (**Roll/HDG**, **Pitch/IAS**, **Yaw/Coordination**, **Collective/ALT**) for the native **Airbus H225** in **Microsoft Flight Simulator 2024**.

## Repository Structure
- `DIRETRIZES_AFCS_H225_atualizacao.md`: Master governance, 50/50 decision split, AI roles, and `Coordinator Handoff Request` protocol.
- `ESTADO_ATUAL.md`: Live state tracker across sessions (current phase, confirmed SimVars/L:Vars, PID gains, and open issues).
- `config/`: External JSON/YAML configurations for PID gains and actuator limits.
- `src/`: Core AFCS implementation (`SimConnect` interface, PID controllers, 4-axis logic, and local web panel).
- `tools/`: Diagnostic probes (`simvar_probe.py`) and telemetry CSV analysis scripts.
- `docs/`: Verified H225 variables table and phase acceptance criteria.
- `logs/`: Local flight telemetry CSV logs (ignored by Git).

## Workflow Rules
- Communication with **Claude**, **Perplexity**, and **Manus** is conducted strictly in **English** to optimize token usage.
- Coordination and architectural decisions with **Gemini** are conducted in **Portuguese**.
- Every AI must declare missing prerequisites, generate a Markdown `Coordinator Handoff Request`, and wait for coordinator instructions before advancing.
