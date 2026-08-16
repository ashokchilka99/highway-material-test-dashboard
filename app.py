import json
from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from calculations.aggregate_impact import calculate_aggregate_impact
from calculations.bitumen_ductility import calculate_ductility
from calculations.bitumen_penetration import calculate_penetration
from calculations.bitumen_softening_point import calculate_softening_point
from calculations.cbr import calculate_cbr
from calculations.sieve_analysis import calculate_sieve_analysis
from config.specifications import get_specification
from utils.export import results_to_csv
from utils.validation import evaluate_specification, parse_number_list

st.set_page_config(page_title="Highway Material Test Analysis Dashboard", page_icon="🛣️", layout="wide")
st.title("Highway Material Test Analysis Dashboard")
st.caption("Material quality assessment for highway construction · Educational/project tool, not a professional certification or design tool")

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Project details")
    project = st.text_input("Project name", "Highway Materials Study")
    test_date = st.date_input("Test date", date.today())
    material = st.text_input("Material/source", "")
    location = st.text_input("Location", "")
    remarks = st.text_area("Remarks", "")
    st.divider()
    page = st.radio("Go to", ["Dashboard / Overview", "Sieve Analysis", "Aggregate Impact Value", "CBR Test", "Bitumen Penetration", "Bitumen Ductility", "Bitumen Softening Point", "Test History", "Export Results"])

def show_spec(test_key, value):
    spec = get_specification(test_key)
    status = evaluate_specification(value, spec)
    st.caption(f"Source/standard: {spec.get('standard', 'Not configured')}")
    st.caption(f"Specification: min={spec.get('min') if spec.get('min') is not None else '—'}, max={spec.get('max') if spec.get('max') is not None else '—'}")
    st.info(spec.get("notes", "No notes configured."))
    st.subheader(f"Status: {status}")
    return status, spec

def save_result(test_name, key_result, status, observations, calculated, spec):
    st.session_state.history.append({"test_name": test_name, "date": str(test_date), "project": project, "material/source": material, "location": location, "key_result": key_result, "status": status, "observations": observations, "calculated": calculated, "specification": spec, "remarks": remarks})
    st.success("Result saved to this session's history.")

def number_list_input(label, help_text):
    return st.text_input(label, help=help_text, placeholder="Example: 10, 12.5, 15")

if page == "Dashboard / Overview":
    st.subheader("Overview")
    st.write("Select a test from the sidebar. Enter observations, review transparent calculations, and save completed results to the current session.")
    cols = st.columns(3)
    for col, name, desc in zip(cols * 2, ["Sieve Analysis", "Aggregate Impact Value", "CBR Test", "Bitumen Penetration", "Bitumen Ductility", "Bitumen Softening Point"], ["Gradation and particle-size distribution", "Impact resistance indicator", "Bearing capacity indicator", "Binder consistency", "Binder elongation", "Temperature susceptibility"]):
        col.metric(name, desc)
    st.warning("No specification limits are pre-filled. Configure only verified project/standard limits in config/specifications.py.")

elif page == "Sieve Analysis":
    st.header("1. Sieve Analysis")
    st.write("% retained = mass retained ÷ total sample mass × 100. Cumulative % retained is the running total; % passing = 100 − cumulative % retained.")
    c1, c2 = st.columns(2)
    with c1:
        sizes_text = number_list_input("Sieve sizes (mm)", "Enter largest to smallest sieve sizes, separated by commas.")
        masses_text = number_list_input("Mass retained on each sieve (g)", "Use the same order and number of values as sieve sizes.")
    with c2:
        total = st.number_input("Total sample mass (g)", min_value=0.0, value=1000.0, step=10.0)
    if st.button("Calculate sieve analysis"):
        try:
            sizes, masses = parse_number_list(sizes_text, "sieve sizes"), parse_number_list(masses_text, "retained masses")
            result = calculate_sieve_analysis(sizes, masses, total)
            st.dataframe(result["table"], use_container_width=True)
            st.metric("Retained mass check", f"{result['retained_total']:.2f} g", f"Difference: {result['mass_difference']:.2f} g")
            fig = px.line(result["table"].sort_values("Sieve size (mm)"), x="Sieve size (mm)", y="% passing", markers=True, log_x=True, title="Particle-size distribution")
            fig.update_xaxes(autorange="reversed")
            st.plotly_chart(fig, use_container_width=True)
            status, spec = show_spec("sieve_analysis", None)
            if st.button("Save sieve result"): save_result("Sieve Analysis", f"{result['retained_total']:.2f} g retained", status, {"sizes_mm": sizes, "masses_g": masses, "total_g": total}, result, spec)
        except ValueError as exc: st.error(str(exc))

elif page == "Aggregate Impact Value":
    st.header("2. Aggregate Impact Value")
    st.write("AIV = mass passing the specified sieve after impact ÷ original oven-dry mass × 100. The applicable sieve and method must be verified separately.")
    dry = st.number_input("Oven-dry sample mass (g)", min_value=0.0, value=500.0)
    passing = st.number_input("Mass passing specified sieve after impact (g)", min_value=0.0, value=100.0)
    if st.button("Calculate aggregate impact value"):
        try:
            result = calculate_aggregate_impact(dry, passing); st.metric("Aggregate Impact Value", f"{result['impact_value']:.2f}%")
            status, spec = show_spec("aggregate_impact", result["impact_value"])
            if st.button("Save aggregate impact result"): save_result("Aggregate Impact Value", f"{result['impact_value']:.2f}%", status, {"dry_mass_g": dry, "passing_mass_g": passing}, result, spec)
        except ValueError as exc: st.error(str(exc))

elif page == "CBR Test":
    st.header("3. CBR Test")
    st.write("Enter measured penetration/load pairs. Loads at 2.5 mm and 5.0 mm are linearly interpolated when those points are within the observed range. Reference loads are intentionally entered by the user from the verified method.")
    pen_text, load_text = number_list_input("Penetrations (mm)", "Example: 0, 1.25, 2.5, 5"), number_list_input("Corresponding loads", "Use the same number of load values.")
    condition = st.selectbox("Sample condition", ["Not specified", "Soaked", "Unsoaked"])
    ref_text = st.text_input("Reference loads at 2.5 mm, 5.0 mm (optional)", placeholder="Example: 70, 105")
    if st.button("Calculate CBR"):
        try:
            p, l = parse_number_list(pen_text, "penetrations"), parse_number_list(load_text, "loads")
            refs = None
            if ref_text.strip():
                vals = parse_number_list(ref_text, "reference loads")
                if len(vals) != 2: raise ValueError("Enter exactly two reference loads: 2.5 mm and 5.0 mm.")
                refs = {2.5: vals[0], 5.0: vals[1]}
            result = calculate_cbr(p, l, refs); st.dataframe(result["curve"], use_container_width=True)
            st.write("Interpolated loads:", result["loads_at_targets"])
            if result["cbr"]: st.write("CBR values (%):", {f"{k:g} mm": round(v, 2) for k, v in result["cbr"].items()})
            fig = px.line(result["curve"], x="Penetration (mm)", y="Load", markers=True, title="Load–penetration curve"); st.plotly_chart(fig, use_container_width=True)
            final = max(result["cbr"].values()) if result["cbr"] else None
            status, spec = show_spec("cbr", final)
            if st.button("Save CBR result"): save_result("CBR Test", f"{final:.2f}%" if final is not None else "Calculated loads only", status, {"penetrations": p, "loads": l, "condition": condition, "reference_loads": refs}, result, spec)
        except ValueError as exc: st.error(str(exc))

elif page in ["Bitumen Penetration", "Bitumen Ductility", "Bitumen Softening Point"]:
    test_map = {"Bitumen Penetration": ("bitumen_penetration", calculate_penetration, "Penetration readings", "0.1 mm"), "Bitumen Ductility": ("bitumen_ductility", calculate_ductility, "Ductility readings", "cm"), "Bitumen Softening Point": ("bitumen_softening_point", calculate_softening_point, "Ring/trial temperatures", "°C")}
    key, calculator, label, unit = test_map[page]
    st.header(page); readings_text = number_list_input(f"{label} ({unit})", "Enter readings separated by commas.")
    temp = st.number_input("Test temperature (°C)", value=25.0) if key != "bitumen_softening_point" else None
    if st.button(f"Calculate {page.lower()}"):
        try:
            readings = parse_number_list(readings_text, label.lower())
            result = calculator(readings, temp) if key != "bitumen_softening_point" else calculator(readings)
            st.dataframe(pd.DataFrame({"Trial": range(1, len(readings) + 1), f"Reading ({unit})": readings}), use_container_width=True)
            st.metric("Average", f"{result['mean']:.2f} {unit}")
            st.metric("Variation/range", f"{result.get('range', result.get('difference')):.2f} {unit}")
            value = result["mean"]; status, spec = show_spec(key, value)
            if st.button(f"Save {page.lower()} result"): save_result(page, f"{value:.2f} {unit}", status, {"readings": readings, "temperature_c": temp}, result, spec)
        except ValueError as exc: st.error(str(exc))

elif page == "Test History":
    st.header("Test History")
    if st.session_state.history:
        history = pd.DataFrame([{k: r[k] for k in ["test_name", "date", "material/source", "key_result", "status"]} for r in st.session_state.history])
        selected = st.multiselect("Filter by test type", sorted(history.test_name.unique()), default=sorted(history.test_name.unique()))
        st.dataframe(history[history.test_name.isin(selected)], use_container_width=True)
    else: st.info("No results saved in this session yet.")

elif page == "Export Results":
    st.header("Export Results")
    if st.session_state.history:
        st.download_button("Export results as CSV", data=results_to_csv(st.session_state.history), file_name="highway_material_test_results.csv", mime="text/csv")
        st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True)
    else: st.info("Save at least one result before exporting.")
