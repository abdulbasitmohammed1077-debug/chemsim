import math
from io import StringIO

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="ChemSim | Chemical Engineering Lab",
    page_icon="⚗️",
    layout="wide",
)

# -------------------- Shared helpers --------------------
def metric_row(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)

def csv_download(df, filename, label="Download CSV"):
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        use_container_width=True,
    )

def section_intro(title, description):
    st.title(title)
    st.write(description)

# -------------------- Header and navigation --------------------
st.title("⚗️ ChemSim")
st.caption("A virtual Chemical Engineering laboratory | Educational simulations")
st.info(
    "This is an educational portfolio project. Simulated values are not plant "
    "measurements, laboratory results, or proof that water is safe to drink."
)

page = st.sidebar.radio(
    "Laboratory",
    [
        "Overview",
        "Reaction simulator",
        "Water quality lab",
        "Industrial process",
        "Data analysis center",
    ],
)
st.sidebar.divider()
st.sidebar.caption("Built with Python, Streamlit, Pandas, NumPy and Plotly.")

# -------------------- Overview --------------------
if page == "Overview":
    section_intro(
        "Welcome to ChemSim",
        "Explore three introductory Chemical Engineering simulations and a "
        "data-analysis workspace. Change inputs, inspect interactive graphs, "
        "and download your results.",
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Laboratories", "3")
    c2.metric("Core language", "Python")
    c3.metric("Interactive charts", "Yes")

    st.subheader("Choose a laboratory")
    cards = st.columns(3)
    with cards[0]:
        st.markdown("### 🧪 Reaction")
        st.write("Explore how temperature and concentration affect a first-order reaction.")
    with cards[1]:
        st.markdown("### 💧 Water quality")
        st.write("Review pH, turbidity, temperature, dissolved oxygen and conductivity.")
    with cards[2]:
        st.markdown("### 🏭 Industrial process")
        st.write("Explore a simplified process model and operating-condition trends.")

    st.subheader("How to use the website")
    st.markdown(
        """
        1. Choose a laboratory from the sidebar.
        2. Change the controls to define an experiment.
        3. Read the calculated results and interactive charts.
        4. Download a CSV report when available.
        5. Use **Data analysis center** to upload your own CSV dataset.
        """
    )
    st.warning(
        "Always label whether data are simulated or measured. Real engineering "
        "decisions require validated models, reliable measurements and expert review."
    )

# -------------------- Reaction simulator --------------------
elif page == "Reaction simulator":
    section_intro(
        "🧪 Reaction rate simulator",
        "Model a simple irreversible first-order reaction: A → products. "
        "The rate constant changes with temperature according to the Arrhenius equation.",
    )
    st.latex(r"k = A e^{-E_a/(RT)} \qquad -r_A = k C_A")
    st.caption(
        "Assumptions: constant activation energy, constant pre-exponential factor, "
        "constant-volume batch system and first-order kinetics."
    )

    with st.sidebar:
        st.subheader("Reaction settings")
        temp_c = st.slider("Temperature (°C)", 0, 100, 25, key="rx_temp")
        initial_conc = st.slider(
            "Initial concentration (mol/L)", 0.1, 5.0, 1.0, 0.1, key="rx_conc"
        )
        activation = st.slider(
            "Activation energy (kJ/mol)", 10, 100, 40, 1, key="rx_ea"
        )
        pre_exponential = st.number_input(
            "Pre-exponential factor A (1/s)",
            min_value=0.01,
            max_value=1_000_000_000.0,
            value=1_000_000.0,
            format="%.2f",
        )
        duration = st.slider("Simulation duration (seconds)", 10, 500, 100, 10)

    gas_constant = 8.314
    kelvin = temp_c + 273.15
    k = pre_exponential * math.exp(-(activation * 1000) / (gas_constant * kelvin))
    time = np.linspace(0, duration, 150)
    concentration = initial_conc * np.exp(-k * time)
    rate = k * concentration

    metric_row([
        ("Temperature", f"{temp_c} °C", "Selected reaction temperature"),
        ("Rate constant k", f"{k:.5g} s⁻¹", "Arrhenius rate constant"),
        ("Initial rate", f"{k * initial_conc:.5g} mol/L/s", "Rate at time zero"),
        ("Final concentration", f"{concentration[-1]:.4g} mol/L", "At end of simulation"),
    ])

    graph_data = pd.DataFrame({
        "Time (s)": time,
        "Reactant concentration (mol/L)": concentration,
        "Reaction rate (mol/L/s)": rate,
    })
    tab1, tab2 = st.tabs(["Concentration over time", "Reaction rate over time"])
    with tab1:
        fig = px.line(
            graph_data, x="Time (s)", y="Reactant concentration (mol/L)",
            title="Reactant A remaining in the batch reactor"
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
    with tab2:
        fig = px.line(
            graph_data, x="Time (s)", y="Reaction rate (mol/L/s)",
            title="Reaction rate as reactant is consumed"
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Compare temperature conditions")
    comparison_temps = [temp_c, min(temp_c + 20, 100), max(temp_c - 20, 0)]
    comparison_rows = []
    for t_c in sorted(set(comparison_temps)):
        kk = pre_exponential * math.exp(
            -(activation * 1000) / (gas_constant * (t_c + 273.15))
        )
        comparison_rows.append({
            "Temperature (°C)": t_c,
            "Rate constant (1/s)": kk,
            "Initial rate (mol/L/s)": kk * initial_conc,
        })
    comparison = pd.DataFrame(comparison_rows)
    st.dataframe(comparison, use_container_width=True, hide_index=True)
    csv_download(graph_data, "chemsim_reaction_simulation.csv", "Download reaction results")

# -------------------- Water quality lab --------------------
elif page == "Water quality lab":
    section_intro(
        "💧 Water quality analysis",
        "Enter sample measurements to create a basic screening report. "
        "The reference values below are illustrative project settings, not a "
        "complete regulatory assessment or a drinking-water safety certificate.",
    )

    with st.sidebar:
        st.subheader("Water sample measurements")
        sample_name = st.text_input("Sample name", "Sample A")
        ph = st.slider("pH", 0.0, 14.0, 7.2, 0.1)
        turbidity = st.number_input("Turbidity (NTU)", 0.0, 1000.0, 3.0, 0.1)
        water_temp = st.number_input("Temperature (°C)", -5.0, 60.0, 22.0, 0.5)
        oxygen = st.number_input("Dissolved oxygen (mg/L)", 0.0, 30.0, 6.0, 0.1)
        conductivity = st.number_input("Conductivity (µS/cm)", 0.0, 10000.0, 400.0, 10.0)

    # These are explicitly project screening thresholds, not a compliance determination.
    checks = [
        ("pH", ph, "6.5–8.5", 6.5 <= ph <= 8.5, "unitless"),
        ("Turbidity", turbidity, "≤ 5", turbidity <= 5, "NTU"),
        ("Temperature", water_temp, "Project reference ≤ 25", water_temp <= 25, "°C"),
        ("Dissolved oxygen", oxygen, "Project reference ≥ 5", oxygen >= 5, "mg/L"),
        ("Conductivity", conductivity, "Record and compare with local guidance", None, "µS/cm"),
    ]
    metric_row([
        ("Sample", sample_name, "Name entered for this sample"),
        ("pH", f"{ph:.1f}", "Acidity/alkalinity"),
        ("Turbidity", f"{turbidity:.1f} NTU", "Cloudiness"),
        ("Dissolved oxygen", f"{oxygen:.1f} mg/L", "Oxygen dissolved in water"),
    ])

    report_rows = []
    for parameter, value, reference, passed, unit in checks:
        if passed is True:
            status = "Within project screening range"
        elif passed is False:
            status = "Outside project screening range"
        else:
            status = "Measurement recorded; interpret using local standard"
        report_rows.append({
            "Sample": sample_name,
            "Parameter": parameter,
            "Value": value,
            "Unit": unit,
            "Project reference": reference,
            "Screening result": status,
        })
    report = pd.DataFrame(report_rows)
    st.subheader("Sample screening report")
    st.dataframe(report, use_container_width=True, hide_index=True)

    st.subheader("Measurement profile")
    chart_df = pd.DataFrame({
        "Parameter": ["pH", "Turbidity (NTU)", "Temperature (°C)",
                      "Dissolved oxygen (mg/L)", "Conductivity (µS/cm)"],
        "Measurement": [ph, turbidity, water_temp, oxygen, conductivity],
    })
    fig = px.bar(chart_df, x="Parameter", y="Measurement", title="Entered sample measurements")
    fig.update_layout(template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)
    csv_download(report, "chemsim_water_quality_report.csv", "Download water report")

    st.warning(
        "A few measurements cannot establish whether water is safe to drink. "
        "Microbiological tests, additional chemical tests, sampling quality and "
        "applicable Ethiopian or WHO requirements may also be necessary."
    )

# -------------------- Industrial process simulator --------------------
elif page == "Industrial process":
    section_intro(
        "🏭 Industrial process simulator",
        "Explore a deliberately simplified, simulated process-performance model. "
        "The model creates illustrative efficiency trends; it is not a validated "
        "design equation for any real factory.",
    )
    with st.sidebar:
        st.subheader("Operating conditions")
        process_temp = st.slider("Operating temperature (°C)", 30, 150, 80)
        pressure = st.slider("Operating pressure (bar)", 1.0, 20.0, 5.0, 0.5)
        feed_rate = st.slider("Feed rate (arbitrary units)", 10, 200, 100, 5)
        target_temp = st.slider("Model's reference temperature (°C)", 30, 150, 85)

    # Illustrative response surface, bounded to 0–100%.
    temp_penalty = ((process_temp - target_temp) / 45.0) ** 2
    pressure_penalty = ((pressure - 8.0) / 12.0) ** 2
    efficiency = max(0.0, min(100.0, 92.0 - 35.0 * temp_penalty - 22.0 * pressure_penalty))
    simulated_output = feed_rate * efficiency / 100.0

    metric_row([
        ("Temperature", f"{process_temp} °C", "Selected operating temperature"),
        ("Pressure", f"{pressure:.1f} bar", "Selected operating pressure"),
        ("Simulated efficiency", f"{efficiency:.1f}%", "Illustrative model output"),
        ("Simulated production", f"{simulated_output:.1f}", "Arbitrary output units"),
    ])

    st.subheader("Temperature effect at selected pressure")
    temps = np.linspace(30, 150, 100)
    efficiencies = [
        max(0.0, min(100.0, 92.0 - 35.0 * ((t - target_temp) / 45.0) ** 2
                     - 22.0 * ((pressure - 8.0) / 12.0) ** 2))
        for t in temps
    ]
    process_df = pd.DataFrame({
        "Temperature (°C)": temps,
        "Simulated efficiency (%)": efficiencies,
    })
    fig = px.line(
        process_df, x="Temperature (°C)", y="Simulated efficiency (%)",
        title="Illustrative efficiency response"
    )
    fig.add_vline(x=process_temp, line_dash="dash", annotation_text="Selected temperature")
    fig.update_layout(template="plotly_white", yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Operating condition summary")
    summary = pd.DataFrame([{
        "Temperature (°C)": process_temp,
        "Pressure (bar)": pressure,
        "Feed rate (arbitrary units)": feed_rate,
        "Simulated efficiency (%)": efficiency,
        "Simulated production (arbitrary units)": simulated_output,
    }])
    st.dataframe(summary, use_container_width=True, hide_index=True)
    csv_download(process_df, "chemsim_process_simulation.csv", "Download process data")
    st.caption(
        "The apparent optimum depends on the assumed model parameters. "
        "Do not use this simulation to operate or control real equipment."
    )

# -------------------- Data analysis center --------------------
elif page == "Data analysis center":
    section_intro(
        "📊 Data analysis center",
        "Upload a CSV file containing experimental or simulated numeric data. "
        "Choose columns to explore relationships and download a cleaned copy.",
    )
    st.write("Your CSV should have column headers in its first row.")
    template = pd.DataFrame({
        "Temperature_C": [20, 30, 40, 50, 60],
        "Pressure_bar": [2, 2.5, 3, 3.5, 4],
        "Efficiency_percent": [60, 68, 75, 81, 78],
    })
    csv_download(template, "chemsim_example_dataset.csv", "Download example CSV template")

    uploaded = st.file_uploader("Upload your CSV dataset", type=["csv"])
    if uploaded is not None:
        try:
            df = pd.read_csv(uploaded)
            if df.empty:
                st.error("The uploaded CSV has no data rows.")
            else:
                st.success(f"Loaded {len(df)} rows and {len(df.columns)} columns.")
                st.subheader("Data preview")
                st.dataframe(df.head(100), use_container_width=True)

                numeric_cols = df.select_dtypes(include=np.number).columns.tolist()
                if len(numeric_cols) >= 1:
                    x_col = st.selectbox("Choose horizontal axis (X)", numeric_cols)
                    y_options = [c for c in numeric_cols if c != x_col]
                    if y_options:
                        y_col = st.selectbox("Choose vertical axis (Y)", y_options)
                        plot_df = df[[x_col, y_col]].dropna()
                        fig = px.scatter(
                            plot_df, x=x_col, y=y_col,
                            trendline="ols" if len(plot_df) >= 3 else None,
                            title=f"{y_col} versus {x_col}",
                        )
                        fig.update_layout(template="plotly_white")
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("Add another numeric column to create an X–Y comparison.")
                    st.subheader("Descriptive statistics")
                    st.dataframe(df[numeric_cols].describe().T, use_container_width=True)
                else:
                    st.warning("No numeric columns were found. Check your CSV headers and values.")

                csv_download(df, "chemsim_uploaded_data_copy.csv", "Download uploaded data")
        except Exception as exc:
            st.error(f"Could not read this CSV file: {exc}")
    else:
        st.info("No file uploaded yet. Try downloading the example CSV template first.")

st.divider()
st.caption(
    "ChemSim is an educational project. Validate equations, assumptions, units, "
    "measurement methods and applicable standards before using results outside learning."
)
