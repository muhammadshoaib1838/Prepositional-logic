import streamlit as st
import pandas as pd
import itertools
import re

# -----------------------------
# UI CONFIG
# -----------------------------
st.set_page_config(page_title="Propositional Logic Simulator", layout="wide")

# -----------------------------
# STYLE (Professional UI)
# -----------------------------
st.markdown("""
<style>
.big-title {
    font-size: 40px;
    font-weight: bold;
    color: #1f77b4;
}
.card {
    background-color: #f8f9fa;
    padding: 15px;
    border-radius: 10px;
    margin-bottom: 15px;
}
button[kind="primary"] {
    background-color: #2563eb !important;
    color: white !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="big-title">🧠 Propositional Logic Simulator</div>', unsafe_allow_html=True)

# -----------------------------
# HELP TEXT
# -----------------------------
st.markdown("""
**Supported Operators:**
- AND → &
- OR → |
- NOT → ~
- IMPLIES → ->
- BICONDITIONAL → <->

Example: `(P & Q) -> R`
""")

# -----------------------------
# INPUT
# -----------------------------
formula = st.text_input("Enter Logical Formula", "(P & Q) -> R")

# -----------------------------
# EXAMPLES
# -----------------------------
examples = {
    "Implication": "(P & Q) -> R",
    "Biconditional": "P <-> Q",
    "Simple AND": "P & Q",
    "Simple OR": "P | Q",
    "Negation": "~P"
}

selected_example = st.selectbox("Choose Example", list(examples.keys()))

if st.button("Load Example"):
    formula = examples[selected_example]

# -----------------------------
# PARSE VARIABLES
# -----------------------------
def extract_variables(expr):
    return sorted(set(re.findall(r'\b[A-Z]\b', expr)))

variables = extract_variables(formula)

# -----------------------------
# MANUAL ASSIGNMENT
# -----------------------------
st.subheader("🔧 Assign Truth Values")

assignment = {}
cols = st.columns(len(variables) if variables else 1)

for i, var in enumerate(variables):
    assignment[var] = cols[i].selectbox(var, [True, False])

# -----------------------------
# CONVERT OPERATORS
# -----------------------------
def convert_expression(expr):
    expr = expr.replace("<->", "==")
    expr = expr.replace("->", "<=")
    return expr

# -----------------------------
# EVALUATE
# -----------------------------
def evaluate(expr, values):
    try:
        expr = convert_expression(expr)
        return eval(expr, {}, values)
    except:
        return "Error"

# -----------------------------
# SINGLE RESULT
# -----------------------------
st.subheader("📊 Result")

if st.button("Evaluate"):
    result = evaluate(formula, assignment)
    st.success(f"Result: {result}")

# -----------------------------
# TRUTH TABLE
# -----------------------------
st.subheader("📋 Truth Table")

def generate_truth_table(expr, vars):
    table = []
    expr = convert_expression(expr)

    for values in itertools.product([True, False], repeat=len(vars)):
        row = dict(zip(vars, values))
        try:
            result = eval(expr, {}, row)
        except:
            result = "Error"
        row["Result"] = result
        table.append(row)

    return pd.DataFrame(table)

if st.button("Generate Truth Table"):
    df = generate_truth_table(formula, variables)
    st.dataframe(df)

    # CSV Download
    csv = df.to_csv(index=False)
    st.download_button("Download CSV", csv, "truth_table.csv")

    # -----------------------------
    # CLASSIFICATION
    # -----------------------------
    if "Error" not in df["Result"].values:
        if all(df["Result"]):
            st.success("Tautology")
        elif not any(df["Result"]):
            st.error("Contradiction")
        else:
            st.warning("Contingency")

# -----------------------------
# EXPLANATION
# -----------------------------
st.subheader("🧾 Explanation")

st.info("""
1. Variables are extracted from the formula.
2. All combinations of True/False are generated.
3. Expression is evaluated for each combination.
4. Results determine:
   - Tautology (always True)
   - Contradiction (always False)
   - Contingency (mixed)
""")

# -----------------------------
# RESET
# -----------------------------
if st.button("Reset"):
    st.experimental_rerun()
