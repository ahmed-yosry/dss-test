import streamlit as st
import pandas as pd

st.set_page_config(page_title="Amazon Delivery DSS", layout="wide")
st.title("Data Input")
st.write("Edit the table, weights and directions below. The other pages use these values automatically.")

# ---------- 1. Default data (from Person 1) ----------
# Rows = alternatives, columns = criteria
default_data = pd.DataFrame({
    "Alternative": ["DHL", "FedEx", "UPS", "Aramex"],
    "Cost ($)": [12, 15, 13, 10],
    "Delivery Time (Days)": [2, 3, 2, 4],
    "Quality (1-10)": [9, 8, 9, 7],
    "Risk (1-10)": [2, 3, 2, 4],
    "Reliability (1-10)": [9, 8, 9, 7],
})

# Default direction of each criterion (from Person 1's "Criteria explanation")
default_direction = {
    "Cost ($)": "Lower is better",
    "Delivery Time (Days)": "Lower is better",
    "Quality (1-10)": "Higher is better",
    "Risk (1-10)": "Lower is better",
    "Reliability (1-10)": "Higher is better",
}

# Suggested starting weights (the team must agree on these). They add up to 1.
default_weights = {
    "Cost ($)": 0.25,
    "Delivery Time (Days)": 0.25,
    "Quality (1-10)": 0.20,
    "Risk (1-10)": 0.15,
    "Reliability (1-10)": 0.15,
}

# ---------- 2. Editable table ----------
st.subheader("1. Decision Matrix")
data = st.data_editor(default_data, num_rows="dynamic")

criteria = [c for c in data.columns if c != "Alternative"]

# ---------- 3. Weights ----------
st.subheader("2. Criteria Weights")
st.caption("Type how important each criterion is. They do not have to add up to 1, the app fixes it for you.")

cols = st.columns(len(criteria))
raw_weights = {}
for col, c in zip(cols, criteria):
    raw_weights[c] = col.number_input(
        c, min_value=0.0, max_value=1.0, value=float(default_weights.get(c, 0.2)),
        step=0.05, key=f"w_{c}",
    )

total = sum(raw_weights.values())
if total == 0:
    st.error("All weights are zero. Please give at least one criterion a weight above 0.")
    weights = {c: 1 / len(criteria) for c in criteria}
else:
    weights = {c: w / total for c, w in raw_weights.items()}  # normalized, sum = 1
    if abs(total - 1) > 0.001:
        st.warning(f"Your weights added up to {total:.2f}, so they were scaled to add up to 1.")

st.table(pd.DataFrame([weights], index=["Normalized weight"]).round(3))

# ---------- 4. Direction ----------
st.subheader("3. Direction of each criterion")
cols = st.columns(len(criteria))
direction = {}
for col, c in zip(cols, criteria):
    options = ["Higher is better", "Lower is better"]
    default = default_direction.get(c, "Higher is better")
    direction[c] = col.selectbox(c, options, index=options.index(default), key=f"d_{c}")

# ---------- 5. Basic checks ----------
problems = []
if len(data) < 2:
    problems.append("Add at least 2 alternatives.")
if data["Alternative"].isna().any() or (data["Alternative"].astype(str).str.strip() == "").any():
    problems.append("Every row needs an alternative name.")
if data[criteria].isna().any().any():
    problems.append("The table has empty cells. Fill them in.")

if problems:
    for p in problems:
        st.error(p)
else:
    st.success("Data looks good.")

# ---------- 6. Save for the other pages ----------
# Persons 3, 4 and 5 read these three keys:
#   data      -> table (alternatives x criteria)
#   weights   -> {"Cost ($)": 0.25, ...} (sums to 1)
#   direction -> {"Cost ($)": "Lower is better", ...}
st.session_state["data"] = data
st.session_state["weights"] = weights
st.session_state["direction"] = direction
