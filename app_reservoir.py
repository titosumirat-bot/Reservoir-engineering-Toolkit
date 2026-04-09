import streamlit as st

st.set_page_config(
    page_title="Reservoir Engineering Toolkit",
    layout="wide",
)

# Custom CSS

st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background-color: #0E1117;
    color: white;
}
</style>
""", unsafe_allow_html=True)

st.title("🛢️ Reservoir Engineering Toolkit")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.title("Reservoir Engineering Learning App")

menu = st.sidebar.selectbox("Pilih Modul", [
    "Decline Curve Analysis",
    "Material Balance (Simple)",
    "Drive Mechanism",
    "Relative Permeability",
    "Aquifer Model",
    "History Matching"
])

# =========================
# DECLINE CURVE
# =========================
if menu == "Decline Curve Analysis":
    st.header("Decline Curve Analysis (Exponential)")

    qi = st.number_input("Initial Rate (STB/day)", value=1000)
    di_dca = st.number_input("Decline Rate (per year)", value=0.2)
    t = np.linspace(0, 10, 50)

    q = qi * np.exp(-di_dca * t)

    df = pd.DataFrame({
        "Time (years)": t,
        "Rate (STB/day)": q
    })

    st.write(df)


# EXPORT
    import io
    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
      df.to_excel(writer, index=False)

    st.download_button(
    "Download DCA Result",
    buffer.getvalue(),
    "dca_result.xlsx"
    )
    fig, ax = plt.subplots()
    ax.plot(t, q)
    ax.set_xlabel("Time (years)")
    ax.set_ylabel("Rate (STB/day)")
    ax.set_title("Decline Curve")

    st.pyplot(fig)

# =========================
# MATERIAL BALANCE
# =========================
elif menu == "Material Balance (Simple)":
    st.header("Material Balance (Tank Model)")

    N = st.number_input("OOIP (STB)", value=1000000)
    ct = st.number_input("Total Compressibility (1/psi)", value=1e-5)
    pi = st.number_input("Initial Pressure (psi)", value=3000)
    p = st.slider("Current Pressure (psi)", 1000, 3000, 2500)
    col1, col2, col3 = st.columns(3)

    col1.metric("OOIP", "1,000,000 STB")
    col2.metric("Pressure", "2500 psi")
    col3.metric("Recovery Factor", "25%")
    Np = N * ct * (pi - p)

    st.write(f"Estimated Cumulative Production: {Np:,.0f} STB")

    pressure = np.linspace(3000, 1000, 50)
    production = N * ct * (pi - pressure)

    fig, ax = plt.subplots()
    ax.plot(pressure, production)
    ax.set_xlabel("Pressure (psi)")
    ax.set_ylabel("Cumulative Production (STB)")
    ax.set_title("Material Balance")

    st.pyplot(fig)

# =========================
# Drive Mechanism
# =========================

elif menu == "Drive Mechanism":

    st.header("Drive Mechanism Comparison")

    N = st.number_input("OOIP", value=1_000_000)
    ct = st.number_input("Compressibility", value=1e-5)
    pi = st.number_input("Initial Pressure", value=3000)

    aquifer_strength = st.slider("Aquifer Strength", 0.0, 1.0, 0.5)

    pressure = np.linspace(3000, 1000, 50)

    depletion = N * ct * (pi - pressure)
    water_drive = depletion * (1 + aquifer_strength)

    fig, ax = plt.subplots()
    ax.plot(pressure, depletion, label="Depletion Drive")
    ax.plot(pressure, water_drive, label="Water Drive")

    ax.set_xlabel("Pressure")
    ax.set_ylabel("Cumulative Production")
    ax.legend()

    st.pyplot(fig)

# =========================
# RELATIVE PERMEABILITY
# =========================

elif menu == "Relative Permeability":

    st.header("Relative Permeability Curve")

    Sw = np.linspace(0.2, 1.0, 50)

    krw_end = st.slider("krw endpoint", 0.3, 1.0, 0.7)
    kro_end = st.slider("kro endpoint", 0.3, 1.0, 0.8)

    krw = krw_end * (Sw**2)
    kro = kro_end * ((1 - Sw)**2)

    fig, ax = plt.subplots()
    ax.plot(Sw, krw, label="krw")
    ax.plot(Sw, kro, label="kro")

    ax.set_xlabel("Water Saturation")
    ax.set_ylabel("Relative Permeability")
    ax.legend()

    st.pyplot(fig)

# =========================
# AQUIFER MODEL
# =========================

elif menu == "Aquifer Model":

    st.header("Aquifer Response (Simplified)")

    J = st.number_input("Aquifer Productivity Index", value=10.0)
    pi = st.number_input("Initial Pressure", value=3000)
    p = st.slider("Reservoir Pressure", 1000, 3000, 2500)

    We = J * (pi - p)

    st.metric("Water Influx (We)", f"{We:,.0f} bbl")

# =========================
# HISTORY MATCHING
# =========================

elif menu == "History Matching":

    st.header("📉 History Matching (DCA Model)")

    st.subheader("Upload Data Produksi")

    uploaded_file = st.file_uploader("Upload CSV (Time, Rate)", type=["csv"])

    if uploaded_file:
        df = pd.read_csv(uploaded_file)

        st.write("Data Preview:", df.head())

        t = df["Time"]
        q_actual = df["Rate"]

        # =========================
        # MODEL PARAMETER
        # =========================
        st.subheader("Model Parameters")
        qi = st.number_input("Initial Rate (qi)", value=1000.0)
        di_history = st.slider("Decline Rate (di)", 0.01, 1.0, 0.2)

        q_model = qi * np.exp(-di_history * t)


        # =========================
        # ERROR (RMSE)
        # =========================
        rmse = np.sqrt(np.mean((q_actual - q_model)**2))

        st.metric("RMSE", f"{rmse:.2f}")

        # =========================
        # PLOT
        # =========================
        fig, ax = plt.subplots()

        ax.plot(t, q_actual, 'o', label="Actual")
        ax.plot(t, q_model, '-', label="Model")

        ax.set_xlabel("Time")
        ax.set_ylabel("Rate")
        ax.set_title("History Matching")

        ax.legend()

        st.pyplot(fig)
        
        # =========================
        # EXPORT
        # =========================
        df_result = pd.DataFrame({
            "Time": t,
            "Actual": q_actual,
            "Model": q_model
        })

        import io
        buffer = io.BytesIO()

        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            df_result.to_excel(writer, index=False)

        st.download_button(
            "📥 Download Match Result",
            buffer.getvalue(),
            "history_match.xlsx"
        )