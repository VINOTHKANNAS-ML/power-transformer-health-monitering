"""Dashboard: streamlit run app.py"""
import sys
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from predict import diagnose
from trend import gas_trends

st.set_page_config(page_title="Transformer Health Monitor", layout="wide")
st.title("Power Transformer Health Monitoring")

if not (ROOT / "models" / "fault_model.joblib").exists():
    st.error("Models not found. Run src/download_data.py, src/train_fault.py and src/train_health.py first.")
    st.stop()

single, batch, trend = st.tabs(["Single sample", "Batch CSV", "Trend"])

with single:
    sample = pd.read_csv(ROOT / "data" / "sample_input.csv").iloc[[0]]
    cols = st.columns(4)
    values = {}
    for i, name in enumerate(sample.columns):
        values[name] = cols[i % 4].number_input(name, min_value=0.0, value=float(sample[name].iloc[0]))
    if st.button("Diagnose"):
        res = diagnose(pd.DataFrame([values])).iloc[0]
        (st.warning if res["status"] == "INVESTIGATE" else st.success)(res["status"])
        st.table(res.astype(str).to_frame("result"))

with batch:
    f = st.file_uploader("CSV with the same columns as data/sample_input.csv", type="csv")
    if f:
        data = pd.read_csv(f)
        try:
            out = pd.concat([data, diagnose(data)], axis=1)
            st.dataframe(out)
            st.download_button("Download results", out.to_csv(index=False), "diagnosis.csv")
        except ValueError as e:
            st.error(str(e))

with trend:
    f = st.file_uploader("History CSV: date and gas columns", type="csv", key="history")
    history = pd.read_csv(f if f else ROOT / "data" / "sample_history.csv")
    if not f:
        st.caption("Showing made-up demo history.")
    st.line_chart(history.set_index("date"))
    try:
        st.dataframe(gas_trends(history))
    except ValueError as e:
        st.error(str(e))
