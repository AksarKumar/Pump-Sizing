# ⚙️ Pump Sizing Tool [version with Head vs Flow curve under work]

A Streamlit web app for sizing centrifugal pumps based on hydraulic requirements. Enter your flow conditions, pipe geometry, and fluid properties to instantly get power requirements, flow regime analysis, and pump type recommendations.

---

## Features

- **Hydraulic calculations** — flow velocity, Reynolds number, Darcy friction factor (Swamee–Jain approximation)
- **Power sizing** — hydraulic power, shaft power, motor input power, and installed (nameplate) power with a configurable safety factor
- **Pump type recommendation** — radial, mixed-flow, or axial based on dimensionless specific speed
- **Built-in fluid library** — Water at 25 °C and 60 °C, or enter custom density and viscosity
- **Pipe material roughness** — commercial steel, cast iron, PVC, and concrete presets
- **Sanity checks** — velocity and specific speed flags with colour-coded warnings
- **Full summary table** — exportable parameter summary in a collapsible panel

---

The app will open at `http://localhost:8501` in your browser.

---

## Usage

| Section | Inputs |
|---|---|
| **Sidebar – Fluid** | Fluid preset or custom ρ, μ |
| **Sidebar – Pump & Motor** | Pump efficiency, motor efficiency, safety factor |
| **Main – Flow & Head** | Volumetric flow rate Q (m³/h), total head H (m) |
| **Main – Pipe Geometry** | Inner diameter D (mm), pipe material |

Results update instantly as you adjust any input.

---

## Calculations

| Parameter | Formula / Method |
|---|---|
| Flow velocity | v = Q / A |
| Reynolds number | Re = ρvD / μ |
| Friction factor | Swamee–Jain approximation to Colebrook–White |
| Hydraulic power | P_hyd = ρgQH |
| Shaft power | P_shaft = P_hyd / η_pump |
| Motor input power | P_motor = P_shaft / η_motor |
| Installed power | P_inst = P_motor × safety factor |
| Specific speed | Nq = ω√Q / (gH)^0.75 at 1450 rpm |

**Pump type selection by specific speed (Nq):**
- Nq < 0.8 → Radial (centrifugal)
- 0.8 ≤ Nq < 2.0 → Mixed-flow
- Nq ≥ 2.0 → Axial (propeller)

---

## Limitations

- Friction factor uses the Swamee–Jain approximation (error < 3% vs. Colebrook–White)
- Specific speed is calculated at a fixed assumed speed of 1450 rpm
- NPSH analysis requires suction-side data not currently included
- No pump curve overlay; results reflect design-point sizing only

---

## Roadmap

- [ ] NPSH available vs. required check
- [ ] Imperial unit toggle (GPM, ft, HP, psi)
- [ ] Pump curve upload and operating point overlay
- [ ] CSV export of results
- [ ] Multi-pump series/parallel configuration

---

## Tech Stack

- [Streamlit](https://streamlit.io/) — UI framework
- Python standard library (`math`) — all calculations

---

## Author

Built by Aksar Kumar — chemical engineering student with a focus on simulation and process design tooling.
