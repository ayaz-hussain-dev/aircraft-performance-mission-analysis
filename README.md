# Aircraft Performance & Mission Analysis

A Python toolkit for preliminary aircraft performance, mission analysis and
mass-and-centre-of-gravity checks. It combines aerospace engineering equations
with a clean, testable software structure and configurable aircraft data.

The repository includes a reference single-aisle aircraft and a configurable
hydrogen narrow-body concept for comparing preliminary design assumptions.

## Features

- International Standard Atmosphere from -500 m to 20 km
- Air density, pressure, temperature, speed of sound and viscosity
- Parabolic drag-polar analysis
- Clean, take-off and landing stall speeds
- Accelerated-stall calculations using load factor
- Lift coefficient, drag, L/D and thrust-required calculations
- Density-based thrust lapse and excess-thrust rate of climb
- Preliminary take-off and landing ground-roll estimates
- Breguet cruise-range and loiter-reserve calculations
- Mission fuel burn and segment-by-segment mass tracking
- Mass, moment and CG calculation
- Piecewise-linear forward/aft CG envelope interpolation
- CSV/JSON report generation
- Optional Matplotlib thrust-required plot
- Unit tests and GitHub Actions CI

## Project structure

```text
aircraft-performance-mission-analysis/
├── configs/
│   ├── hydrogen-narrowbody-concept.json
│   └── reference-single-aisle.json
├── src/aircraft_analysis/
│   ├── atmosphere.py
│   ├── performance.py
│   ├── mission.py
│   ├── mass_balance.py
│   ├── config.py
│   ├── reports.py
│   └── cli.py
├── tests/
├── examples/
├── docs/
├── pyproject.toml
└── README.md
```

## Setup

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
python -m pip install -e ".[plot]"
```

Linux/macOS:

```bash
source .venv/bin/activate
python -m pip install -e ".[plot]"
```

## Examples

### ISA conditions at cruise altitude

```bash
aircraft-analysis atmosphere --altitude 11000
```

### Analyse one flight condition

```bash
aircraft-analysis performance   --config configs/hydrogen-narrowbody-concept.json   --mass 80000 --altitude 10000 --speed 230
```

### Generate a performance sweep

```bash
aircraft-analysis performance   --config configs/hydrogen-narrowbody-concept.json   --altitude 10000 --speed-from 120 --speed-to 260   --speed-step 5 --plot
```

This writes:

```text
outputs/performance/
├── performance_sweep.csv
├── summary.json
└── thrust_required.png
```

### Run the mission analysis

```bash
aircraft-analysis mission   --config configs/hydrogen-narrowbody-concept.json
```

### Check mass and CG

```bash
aircraft-analysis cg   --config configs/hydrogen-narrowbody-concept.json
```

### Estimate runway ground roll

```bash
aircraft-analysis runway   --config configs/hydrogen-narrowbody-concept.json   --mass 88515
```

## Test

```bash
python -m unittest discover -s tests -v
```

## Scope

The project is designed for preliminary engineering studies and portfolio
demonstration. It is not a certified flight-planning, performance or
airworthiness tool. Assumptions and model limitations are documented in
[`docs/methods-and-assumptions.md`](docs/methods-and-assumptions.md).
