import streamlit as st
import math

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Pump Sizing Tool",
    page_icon="⚙️",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'IBM Plex Mono', monospace !important;
}

.stApp {
    background-color: #0d1117;
    color: #e6edf3;
}

section[data-testid="stSidebar"] {
    background-color: #161b22;
    border-right: 1px solid #30363d;
}

.result-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 1.2rem 1.5rem;
    margin: 0.5rem 0;
    font-family: 'IBM Plex Mono', monospace;
}

.result-label {
    font-size: 0.72rem;
    color: #8b949e;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.2rem;
}

.result-value {
    font-size: 1.6rem;
    font-weight: 600;
    color: #58a6ff;
}

.result-unit {
    font-size: 0.9rem;
    color: #8b949e;
    margin-left: 0.3rem;
}

.flag-warn {
    background: #2d1b00;
    border-left: 4px solid #e3b341;
    color: #e3b341;
    padding: 0.6rem 1rem;
    border-radius: 4px;
    font-size: 0.9rem;
    margin-top: 0.5rem;
}

.flag-ok {
    background: #0d2818;
    border-left: 4px solid #3fb950;
    color: #3fb950;
    padding: 0.6rem 1rem;
    border-radius: 4px;
    font-size: 0.9rem;
    margin-top: 0.5rem;
}

.stTextInput input, .stNumberInput input, .stSelectbox select {
    background-color: #21262d !important;
    border: 1px solid #30363d !important;
    color: #e6edf3 !important;
    font-family: 'IBM Plex Mono', monospace !important;
}

div[data-testid="stNumberInput"] button {
    background-color: #21262d;
    border-color: #30363d;
    color: #e6edf3;
}

.stSlider [data-baseweb="slider"] {
    margin-top: 0.5rem;
}

hr {
    border-color: #30363d;
}

.section-head {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #8b949e;
    margin-bottom: 0.8rem;
    margin-top: 1.5rem;
}
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# ⚙️ Pump Sizing Tool")
st.markdown("Centrifugal pump sizing based on hydraulic requirements.")
st.divider()

# ── Sidebar – fluid properties ────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Fluid Properties")

    fluid_choice = st.selectbox(
        "Select fluid",
        ["Water (25 °C)", "Water (60 °C)", "Custom"],
    )

    if fluid_choice == "Water (25 °C)":
        rho = 997.0
        mu  = 0.89e-3
    elif fluid_choice == "Water (60 °C)":
        rho = 983.2
        mu  = 0.467e-3
    else:
        rho = st.number_input("Density ρ (kg/m³)", value=1000.0, min_value=1.0, step=1.0)
        mu  = st.number_input("Dynamic viscosity μ (mPa·s)", value=1.0, min_value=0.001, step=0.001) * 1e-3

    st.caption(f"ρ = {rho:.1f} kg/m³ | μ = {mu*1e3:.3f} mPa·s")
    st.divider()

    st.markdown("### Pump & Motor")
    pump_eff  = st.slider("Pump efficiency η_p (%)", 40, 90, 70) / 100
    motor_eff = st.slider("Motor efficiency η_m (%)", 80, 98, 90) / 100
    safety    = st.slider("Power safety factor", 1.0, 1.5, 1.15, step=0.05)

# ── Main inputs ───────────────────────────────────────────────────────────────
st.markdown('<div class="section-head">Flow & Head</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    Q_m3h = st.number_input("Volumetric flow rate Q (m³/h)", value=50.0, min_value=0.01, step=1.0)
with col2:
    H = st.number_input("Total head required H (m)", value=30.0, min_value=0.1, step=1.0)

st.markdown('<div class="section-head">Pipe Geometry</div>', unsafe_allow_html=True)

col3, col4 = st.columns(2)
with col3:
    D_mm = st.number_input("Pipe inner diameter D (mm)", value=100.0, min_value=5.0, step=5.0)
with col4:
    pipe_mat = st.selectbox("Pipe material (roughness)", [
        "Commercial steel (0.046 mm)",
        "Cast iron (0.26 mm)",
        "PVC / drawn tubing (0.0015 mm)",
        "Concrete (1.0 mm)",
    ])

roughness_map = {
    "Commercial steel (0.046 mm)": 0.046e-3,
    "Cast iron (0.26 mm)":         0.26e-3,
    "PVC / drawn tubing (0.0015 mm)": 0.0015e-3,
    "Concrete (1.0 mm)":           1.0e-3,
}
eps = roughness_map[pipe_mat]

# ── Calculations ──────────────────────────────────────────────────────────────
g   = 9.81
Q   = Q_m3h / 3600          # m³/s
D   = D_mm / 1000           # m
A   = math.pi * D**2 / 4    # m²
v   = Q / A                 # flow velocity, m/s

Re  = rho * v * D / mu      # Reynolds number

# Colebrook–White via Swamee-Jain approximation
def friction_factor(Re, eps, D):
    if Re < 2300:
        return 64 / Re
    return 0.25 / (math.log10(eps / (3.7 * D) + 5.74 / Re**0.9))**2

f = friction_factor(Re, eps, D)

# Hydraulic power
P_hyd   = rho * g * Q * H                    # W
P_shaft = P_hyd / pump_eff                   # W (shaft)
P_motor = P_shaft / motor_eff                # W (motor input)
P_inst  = P_motor * safety                   # W (installed / nameplate)

NPSH_a_approx = H * 0.3    # rough estimate placeholder (no suction data)

flow_regime = "Laminar" if Re < 2300 else ("Transitional" if Re < 4000 else "Turbulent")

# Specific speed (dimensionless, SI)
omega = 2 * math.pi * 1450 / 60  # assume 1450 rpm
Ns    = omega * Q**0.5 / (g * H)**0.75

# ── Results ───────────────────────────────────────────────────────────────────
st.divider()
st.markdown("## Results")

r1, r2, r3 = st.columns(3)
with r1:
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Flow velocity</div>
        <div class="result-value">{v:.2f}<span class="result-unit">m/s</span></div>
    </div>""", unsafe_allow_html=True)

with r2:
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Reynolds number</div>
        <div class="result-value">{Re:,.0f}</div>
    </div>""", unsafe_allow_html=True)

with r3:
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Friction factor f</div>
        <div class="result-value">{f:.4f}</div>
    </div>""", unsafe_allow_html=True)

p1, p2, p3 = st.columns(3)
with p1:
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Hydraulic power</div>
        <div class="result-value">{P_hyd/1000:.2f}<span class="result-unit">kW</span></div>
    </div>""", unsafe_allow_html=True)

with p2:
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Shaft power</div>
        <div class="result-value">{P_shaft/1000:.2f}<span class="result-unit">kW</span></div>
    </div>""", unsafe_allow_html=True)

with p3:
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Installed motor (nameplate)</div>
        <div class="result-value">{P_inst/1000:.2f}<span class="result-unit">kW</span></div>
    </div>""", unsafe_allow_html=True)

ns1, ns2 = st.columns(2)
with ns1:
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Specific speed Nq (SI, @1450 rpm)</div>
        <div class="result-value">{Ns:.3f}</div>
    </div>""", unsafe_allow_html=True)

with ns2:
    pump_type = (
        "Radial (centrifugal)" if Ns < 0.8 else
        "Mixed-flow" if Ns < 2.0 else
        "Axial (propeller)"
    )
    st.markdown(f"""
    <div class="result-card">
        <div class="result-label">Recommended pump type</div>
        <div class="result-value" style="font-size:1.1rem; padding-top:0.3rem">{pump_type}</div>
    </div>""", unsafe_allow_html=True)

# ── Flags ─────────────────────────────────────────────────────────────────────
st.divider()
st.markdown("### Checks")

if v > 3.0:
    st.markdown(f'<div class="flag-warn">⚠ Velocity {v:.2f} m/s exceeds recommended 3 m/s — consider a larger pipe diameter.</div>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="flag-ok">✔ Flow velocity {v:.2f} m/s is within acceptable range (≤ 3 m/s).</div>', unsafe_allow_html=True)

st.markdown(f'<div class="flag-ok">✔ Flow regime: <strong>{flow_regime}</strong> (Re = {Re:,.0f})</div>', unsafe_allow_html=True)

if Ns > 2.0:
    st.markdown('<div class="flag-warn">⚠ High specific speed — axial/mixed-flow pump; verify NPSH carefully.</div>', unsafe_allow_html=True)

# ── Summary table ─────────────────────────────────────────────────────────────
st.divider()
with st.expander("📋 Full summary table"):
    st.table({
        "Parameter": [
            "Flow rate Q",
            "Total head H",
            "Pipe diameter D",
            "Fluid density ρ",
            "Fluid viscosity μ",
            "Flow velocity v",
            "Reynolds number Re",
            "Flow regime",
            "Darcy friction factor f",
            "Hydraulic power P_hyd",
            "Shaft power P_shaft",
            "Motor input power P_motor",
            "Installed (nameplate) power",
            "Specific speed Nq",
            "Recommended pump type",
        ],
        "Value": [
            f"{Q_m3h:.2f} m³/h ({Q*1000:.2f} L/s)",
            f"{H:.2f} m",
            f"{D_mm:.1f} mm",
            f"{rho:.1f} kg/m³",
            f"{mu*1e3:.4f} mPa·s",
            f"{v:.3f} m/s",
            f"{Re:,.0f}",
            flow_regime,
            f"{f:.5f}",
            f"{P_hyd/1000:.3f} kW",
            f"{P_shaft/1000:.3f} kW",
            f"{P_motor/1000:.3f} kW",
            f"{P_inst/1000:.3f} kW",
            f"{Ns:.4f}",
            pump_type,
        ],
    })

st.caption("Friction factor via Swamee–Jain approximation. Specific speed at 1450 rpm. NPSH check requires suction-side data.")