import streamlit as st
import numpy as np
import plotly.graph_objects as go
import pandas as pd

# -----------------------------
# PAGE SETTINGS
# -----------------------------
st.set_page_config(page_title="Pump Sizing App", layout="wide")

st.title("Pump Characteristic & Sizing App")

st.write("Simple Chemical Engineering Pump Calculator")

# -----------------------------
# SIDEBAR INPUTS
# -----------------------------
st.sidebar.header("Input Parameters")

flow_input = st.sidebar.number_input(
    "Flow Rate (m³/hr)",
    value=20.0
)

density = st.sidebar.number_input(
    "Density (kg/m³)",
    value=1000.0
)

viscosity = st.sidebar.number_input(
    "Viscosity (Pa.s)",
    value=0.001
)

pipe_diameter = st.sidebar.number_input(
    "Pipe Diameter (m)",
    value=0.1
)

pipe_length = st.sidebar.number_input(
    "Pipe Length (m)",
    value=50.0
)

static_head = st.sidebar.number_input(
    "Static Head (m)",
    value=20.0
)

efficiency = st.sidebar.slider(
    "Pump Efficiency (%)",
    10,
    100,
    70
)

# -----------------------------
# CONSTANTS
# -----------------------------
g = 9.81

# Convert flow to m3/s
Q = flow_input / 3600

# -----------------------------
# VELOCITY
# -----------------------------
area = np.pi * (pipe_diameter ** 2) / 4

velocity = Q / area

# -----------------------------
# REYNOLDS NUMBER
# -----------------------------
Re = (density * velocity * pipe_diameter) / viscosity

# -----------------------------
# FRICTION FACTOR
# -----------------------------
if Re < 2100:
    f = 64 / Re
else:
    f = 0.316 / (Re ** 0.25)

# -----------------------------
# FRICTION HEAD LOSS
# -----------------------------
hf = f * (pipe_length / pipe_diameter) * (velocity ** 2) / (2 * g)

# -----------------------------
# TOTAL DYNAMIC HEAD
# -----------------------------
TDH = static_head + hf

# -----------------------------
# POWER CALCULATION
# -----------------------------
eff = efficiency / 100

power_watts = (density * g * Q * TDH) / eff

power_kw = power_watts / 1000

# -----------------------------
# METRICS
# -----------------------------
st.subheader("Calculated Results")

col1, col2, col3 = st.columns(3)

col1.metric("Velocity (m/s)", round(velocity, 2))
col2.metric("Reynolds Number", round(Re, 0))
col3.metric("Friction Factor", round(f, 4))

col4, col5, col6 = st.columns(3)

col4.metric("Friction Loss (m)", round(hf, 2))
col5.metric("Total Dynamic Head (m)", round(TDH, 2))
col6.metric("Pump Power (kW)", round(power_kw, 2))

# -----------------------------
# GENERATE PUMP CURVE
# -----------------------------
Q_range = np.linspace(0, 100, 200)

# Simple pump curve
pump_head = 60 - 0.02 * (Q_range ** 2)

# System curve
K = 0.02
system_head = static_head + K * (Q_range ** 2)

# -----------------------------
# OPERATING POINT
# -----------------------------
difference = np.abs(pump_head - system_head)

index = np.argmin(difference)

Q_operating = Q_range[index]
H_operating = pump_head[index]

# -----------------------------
# DISPLAY OPERATING POINT
# -----------------------------
st.subheader("Operating Point")

col7, col8 = st.columns(2)

col7.metric(
    "Operating Flow Rate (m³/hr)",
    round(Q_operating, 2)
)

col8.metric(
    "Operating Head (m)",
    round(H_operating, 2)
)

# -----------------------------
# PLOT CURVES
# -----------------------------
st.subheader("Pump Characteristic Curve")

fig = go.Figure()

# Pump curve
fig.add_trace(
    go.Scatter(
        x=Q_range,
        y=pump_head,
        mode='lines',
        name='Pump Curve'
    )
)

# System curve
fig.add_trace(
    go.Scatter(
        x=Q_range,
        y=system_head,
        mode='lines',
        name='System Curve'
    )
)

# Operating point
fig.add_trace(
    go.Scatter(
        x=[Q_operating],
        y=[H_operating],
        mode='markers',
        marker=dict(size=12),
        name='Operating Point'
    )
)

fig.update_layout(
    xaxis_title="Flow Rate (m³/hr)",
    yaxis_title="Head (m)",
    height=600
)

st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# DATA TABLE
# -----------------------------
st.subheader("Pump Curve Data")

df = pd.DataFrame({
    "Flow Rate (m3/hr)": Q_range,
    "Pump Head (m)": pump_head,
    "System Head (m)": system_head
})

st.dataframe(df)

# -----------------------------
# CSV DOWNLOAD
# -----------------------------
csv = df.to_csv(index=False)

st.download_button(
    label="Download Curve Data CSV",
    data=csv,
    file_name="pump_curve_data.csv",
    mime="text/csv"
)

# -----------------------------
# SHOW EQUATIONS
# -----------------------------
with st.expander("Show Engineering Equations"):

    st.latex(r"v = \\frac{Q}{A}")

    st.latex(r"Re = \\frac{\\rho v D}{\\mu}")

    st.latex(r"H_f = f \\frac{L}{D} \\frac{v^2}{2g}")

    st.latex(r"TDH = H_{static} + H_f")

    st.latex(r"P = \\frac{\\rho g Q H}{\\eta}")