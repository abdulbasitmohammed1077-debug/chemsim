import math
from io import StringIO

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="ChemSim",
    page_icon="🧪",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------- Simple mobile-friendly design ----------
st.markdown("""
<style>
    .block-container {max-width: 820px; padding-top: 1.2rem; padding-bottom: 3rem;}
    h1, h2, h3 {letter-spacing: -0.02em;}
    div.stButton > button, div.stDownloadButton > button {
        width: 100%; min-height: 3rem; border-radius: 12px;
        font-weight: 600; white-space: normal;
    }
    div[data-testid="stMetric"] {
        background: rgba(128,128,128,.08); padding: 12px;
        border-radius: 12px; border: 1px solid rgba(128,128,128,.15);
    }
    .small-note {font-size: .92rem; opacity: .8;}
</style>
""", unsafe_allow_html=True)

PAGES = {
    "home": "Home",
    "reaction": "Reaction Lab",
    "water": "Water Quality Lab",
    "industrial": "Industrial Process",
    "data": "Data Analysis",
}

if "page" not in st.session_state:
    st.session_state.page = "home"

def go(page):
    st.session_state.page = page
    st.rerun()

def home_button():
    st.button("← Home", key=f"home_{st.session_state.page}", on_click=go, args=("home",))

def intro(title, description):
    home_button()
    st.title(title)
    st.write(description)
    st.divider()

def metric_row(items):
    cols = st.columns(2)
    for i, (label, value, help_text) in enumerate(items):
        cols[i % 2].metric(label, value, help=help_text)

def csv_download(df, filename, label="Download CSV"):
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        use_container_width=True,
    )

# ---------- Home ----------
if st.session_state.page == "home":
    st.title("🧪 ChemSim")
    st.subheader("Learn Chemical Engineering by experimenting.")
    st.write(
        "Choose one of the activities below. Change the inputs, see what happens, "
        "and learn from the results. No account or special software is needed."
    )
    st.info(
        "ChemSim is an educational simulator. Its calculated values are examples, "
        "not real plant measurements, laboratory results, or safety certifications."
    )

    st.subheader("What would you like to explore?")
    st.markdown("#### 🧪 Reaction Lab")
    st.write("See how temperature and concentration affect a simple chemical reaction.")
    if st.button("Open Reaction Lab", key="open_reaction"):
        go("reaction")

    st.markdown("#### 💧 Water Quality Lab")
    st.write("Enter water measurements and create a simple screening report.")
    if st.button("Open Water Quality Lab", key="open_water"):
        go("water")

    st.markdown("#### 🏭 Industrial Process")
    st.write("Explore how operating conditions affect an illustrative process model.")
    if st.button("Open Industrial Process", key="open_industrial"):
        go("industrial")

    st.markdown("#### 📊 Data Analysis")
    st.write("Upload a CSV file, view your data, and compare numeric columns.")
    if st.button("Open Data Analysis", key="open_data"):
        go("data")

    st.divider()
    st.caption("Made for learning Chemical Engineering • Built with Python")

# ---------- Reaction simulator ----------
elif st.session_state.page == "reaction":
    intro(
        "🧪 Reaction Lab",
        "Explore a simple first-order batch reaction: A → products. Adjust the settings "
        "below and see how the reactant concentration changes over time.",
    )
    with st.expander("Experiment settings", expanded=True):
        temp_c = st.slider("Temperature (°C)", 0, 100, 25)
        initial_conc = st.slider("Starting concentration (mol/L)", 0.1, 5.0, 1.0, 0.1)
        activation = st.slider("Activation energy (kJ/mol)", 10, 100, 40, 1)
        pre_exponential = st.number_input(
            "Pre-exponential factor A (1/s)", min_value=0.01,
            max_value=1_000_000_000.0, value=1_000_000.0, format="%.2f"
        )
        duration = st.slider("Simulation time (seconds)", 10, 500, 100, 10)

    gas_constant = 8.314
    kelvin = temp_c + 273.15
    k = pre_exponential * math.exp(-(activation * 1000) / (gas_constant * kelvin))
    time = np.linspace(0, duration, 150)
    concentration = initial_conc * np.exp(-k * time)
    rate = k * concentration

    metric_row([
        ("Temperature", f"{temp_c} °C", "Selected temperature"),
        ("Rate constant", f"{k:.5g} s⁻¹", "Arrhenius rate constant"),
        ("Initial reaction rate", f"{k * initial_conc:.5g} mol/L/s", "At time zero"),
        ("Final concentration", f"{concentration[-1]:.4g} mol/L", "At the end"),
    ])
    graph_data = pd.DataFrame({
        "Time (s)": time,
        "Reactant concentration (mol/L)": concentration,
        "Reaction rate (mol/L/s)": rate,
    })
    st.subheader("What happens during the reaction?")
    tab1, tab2 = st.tabs(["Concentration", "Reaction rate"])
    with tab1:
        fig = px.line(graph_data, x="Time (s)", y="Reactant concentration (mol/L)")
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
    with tab2:
        fig = px.line(graph_data, x="Time (s)", y="Reaction rate (mol/L/s)")
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Compare temperatures")
    comparison_rows = []
    for t_c in sorted(set([temp_c, min(temp_c + 20, 100), max(temp_c - 20, 0)])):
        kk = pre_exponential * math.exp(
            -(activation * 1000) / (gas_constant * (t_c + 273.15))
        )
        comparison_rows.append({
            "Temperature (°C)": t_c,
            "Rate constant (1/s)": kk,
            "Initial rate (mol/L/s)": kk * initial_conc,
        })
    st.dataframe(pd.DataFrame(comparison_rows), use_container_width=True, hide_index=True)
    csv_download(graph_data, "chemsim_reaction_results.csv")

# ---------- Water quality ----------
elif st.session_state.page == "water":
    intro(
        "💧 Water Quality Lab",
        "Enter sample measurements to make a simple educational screening report. "
        "The reference ranges are illustrative project settings, not a drinking-water certificate.",
    )
    with st.expander("Enter sample measurements", expanded=True):
        sample_name = st.text_input("Sample name", "Sample A")
        ph = st.slider("pH", 0.0, 14.0, 7.2, 0.1)
        turbidity = st.number_input("Turbidity (NTU)", 0.0, 1000.0, 3.0, 0.1)
        water_temp = st.number_input("Temperature (°C)", -5.0, 60.0, 22.0, 0.5)
        oxygen = st.number_input("Dissolved oxygen (mg/L)", 0.0, 30.0, 6.0, 0.1)
        conductivity = st.number_input("Conductivity (µS/cm)", 0.0, 10000.0, 400.0, 10.0)

    checks = [
        ("pH", ph, "6.5–8.5", 6.5 <= ph <= 8.5, "unitless"),
        ("Turbidity", turbidity, "≤ 5", turbidity <= 5, "NTU"),
        ("Temperature", water_temp, "Project reference ≤ 25", water_temp <= 25, "°C"),
        ("Dissolved oxygen", oxygen, "Project reference ≥ 5", oxygen >= 5, "mg/L"),
        ("Conductivity", conductivity, "Compare with local guidance", None, "µS/cm"),
    ]
    metric_row([
        ("Sample", sample_name, "Sample label"),
        ("pH", f"{ph:.1f}", "Acidity / alkalinity"),
        ("Turbidity", f"{turbidity:.1f} NTU", "Cloudiness"),
        ("Dissolved oxygen", f"{oxygen:.1f} mg/L", "Dissolved oxygen"),
    ])
    rows = []
    for parameter, value, reference, passed, unit in checks:
        status = (
            "Within project screening range" if passed is True else
            "Outside project screening range" if passed is False else
            "Recorded; compare with local guidance"
        )
        rows.append({
            "Sample": sample_name, "Parameter": parameter, "Value": value,
            "Unit": unit, "Project reference": reference, "Screening result": status,
        })
    report = pd.DataFrame(rows)
    st.subheader("Your sample report")
    st.dataframe(report, use_container_width=True, hide_index=True)
    chart_df = pd.DataFrame({
        "Parameter": ["pH", "Turbidity", "Temperature", "Dissolved oxygen", "Conductivity"],
        "Measurement": [ph, turbidity, water_temp, oxygen, conductivity],
    })
    fig = px.bar(chart_df, x="Parameter", y="Measurement", title="Entered measurements")
    fig.update_layout(template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)
    csv_download(report, "chemsim_water_quality_report.csv", "Download water report")
    st.warning(
        "These few measurements cannot establish whether water is safe to drink. "
        "Microbiological and additional chemical tests may be needed."
    )

# ---------- Industrial process ----------
elif st.session_state.page == "industrial":
    intro(
        "🏭 Industrial Process",
        "Explore a deliberately simplified process model. Change the operating "
        "conditions and see how the illustrative efficiency estimate responds.",
    )
    with st.expander("Operating conditions", expanded=True):
        process_temp = st.slider("Operating temperature (°C)", 30, 150, 80)
        pressure = st.slider("Operating pressure (bar)", 1.0, 20.0, 5.0, 0.5)
        feed_rate = st.slider("Feed rate (arbitrary units)", 10, 200, 100, 5)
        target_temp = st.slider("Model reference temperature (°C)", 30, 150, 85)

    temp_penalty = ((process_temp - target_temp) / 45.0) ** 2
    pressure_penalty = ((pressure - 8.0) / 12.0) ** 2
    efficiency = max(0.0, min(100.0, 92.0 - 35.0 * temp_penalty - 22.0 * pressure_penalty))
    simulated_output = feed_rate * efficiency / 100.0
    metric_row([
        ("Temperature", f"{process_temp} °C", "Selected operating temperature"),
        ("Pressure", f"{pressure:.1f} bar", "Selected operating pressure"),
        ("Simulated efficiency", f"{efficiency:.1f}%", "Illustrative model output"),
        ("Simulated production", f"{simulated_output:.1f}", "Arbitrary units"),
    ])
    temps = np.linspace(30, 150, 100)
    efficiencies = [
        max(0.0, min(100.0, 92.0 - 35.0 * ((t - target_temp) / 45.0) ** 2
                     - 22.0 * ((pressure - 8.0) / 12.0) ** 2))
        for t in temps
    ]
    process_df = pd.DataFrame({
        "Temperature (°C)": temps, "Simulated efficiency (%)": efficiencies,
    })
    st.subheader("Temperature and efficiency")
    fig = px.line(process_df, x="Temperature (°C)", y="Simulated efficiency (%)")
    fig.add_vline(x=process_temp, line_dash="dash", annotation_text="Your setting")
    fig.update_layout(template="plotly_white", yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)
    summary = pd.DataFrame([{
        "Temperature (°C)": process_temp, "Pressure (bar)": pressure,
        "Feed rate (arbitrary units)": feed_rate,
        "Simulated efficiency (%)": efficiency,
        "Simulated production (arbitrary units)": simulated_output,
    }])
    st.subheader("Your operating summary")
    st.dataframe(summary, use_container_width=True, hide_index=True)
    csv_download(process_df, "chemsim_process_simulation.csv", "Download process data")
    st.caption("This is an illustrative model, not a design or operating tool for real equipment.")

# ---------- Data analysis ----------
elif st.session_state.page == "data":
    intro(
        "📊 Data Analysis",
        "Upload a CSV file to preview your data, calculate summary statistics, "
        "and compare two numeric columns.",
    )
    template = pd.DataFrame({
        "Temperature_C": [20, 30, 40, 50, 60],
        "Pressure_bar": [2, 2.5, 3, 3.5, 4],
        "Efficiency_percent": [60, 68, 75, 81, 78],
    })
    st.download_button(
        "⬇️ Download example CSV", template.to_csv(index=False).encode("utf-8"),
        "chemsim_example_dataset.csv", "text/csv", use_container_width=True
    )
    uploaded = st.file_uploader("Choose your CSV file", type=["csv"])
    if uploaded is None:
        st.info("No file selected yet. Download the example CSV to see the required format.")
    else:
        try:
            df = pd.read_csv(uploaded)
            if df.empty:
                st.error("This CSV has no data rows.")
            else:
                st.success(f"Loaded {len(df)} rows and {len(df.columns)} columns.")
                st.subheader("Data preview")
                st.dataframe(df.head(100), use_container_width=True)
                numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
                if numeric_cols:
                    st.subheader("Explore a relationship")
                    x_col = st.selectbox("Horizontal axis (X)", numeric_cols)
                    y_options = [c for c in numeric_cols if c != x_col]
                    if y_options:
                        y_col = st.selectbox("Vertical axis (Y)", y_options)
                        plot_df = df[[x_col, y_col]].dropna()
                        fig = px.scatter(
                            plot_df, x=x_col, y=y_col,
                            trendline="ols" if len(plot_df) >= 3 else None,
                            title=f"{y_col} versus {x_col}",
                        )
                        fig.update_layout(template="plotly_white")
                        st.plotly_chart(fig, use_container_width=True)
                    st.subheader("Summary statistics")
                    st.dataframe(df[numeric_cols].describe().T, use_container_width=True)
                else:
                    st.warning("No numeric columns were found in this CSV.")
                csv_download(df, "chemsim_data_copy.csv", "Download CSV copy")
        except Exception as exc:
            st.error(f"Could not read this CSV: {exc}")

st.divider()
st.caption(
    "ChemSim is an educational project. Validate equations, assumptions, units "
    "and applicable standards before using results outside learning."
)
