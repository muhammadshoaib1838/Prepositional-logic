import itertools
import re
from typing import Dict, List, Tuple

import pandas as pd
import streamlit as st

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Propositional Logic Simulator",
    page_icon="🧠",
    layout="wide"
)

# =========================================================
# CUSTOM CSS
# =========================================================
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"] {
    background: #f5f7fb;
}

.block-container {
    padding-top: 1.2rem;
    padding-bottom: 1rem;
    max-width: 1450px;
}

.main-title {
    font-size: 2.7rem;
    font-weight: 800;
    color: #111827;
    margin-bottom: 0.2rem;
}

.subtitle {
    color: #6b7280;
    font-size: 1rem;
    margin-bottom: 1rem;
}

.card {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 10px 24px rgba(15, 23, 42, 0.05);
    height: 100%;
}

.section-title {
    font-size: 1.25rem;
    font-weight: 800;
    color: #111827;
    margin-bottom: 10px;
}

.small-note {
    color: #6b7280;
    font-size: 0.92rem;
}

.good-box {
    background: #dcfce7;
    color: #166534;
    border-left: 6px solid #16a34a;
    border-radius: 12px;
    padding: 12px;
    font-weight: 600;
    margin-bottom: 10px;
}

.bad-box {
    background: #fee2e2;
    color: #991b1b;
    border-left: 6px solid #dc2626;
    border-radius: 12px;
    padding: 12px;
    font-weight: 600;
    margin-bottom: 10px;
}

.info-box {
    background: #dbeafe;
    color: #1d4ed8;
    border-left: 6px solid #2563eb;
    border-radius: 12px;
    padding: 12px;
    font-weight: 600;
    margin-bottom: 10px;
}

.help-box {
    background: #fef3c7;
    color: #92400e;
    border-left: 6px solid #d97706;
    border-radius: 12px;
    padding: 12px;
    font-weight: 600;
    margin-bottom: 10px;
}

div[data-baseweb="select"] > div,
div[data-testid="stTextInput"] input {
    border-radius: 12px !important;
}

.stButton > button {
    width: 100%;
    min-height: 46px;
    border-radius: 12px;
    border: none;
    color: white;
    font-weight: 700;
    font-size: 15px;
}

.truth-table-wrap {
    margin-top: 10px;
}

.footer-note {
    color: #6b7280;
    font-size: 0.9rem;
    margin-top: 8px;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# EXAMPLES
# =========================================================
EXAMPLES = {
    "Simple AND": "P AND Q",
    "Simple OR": "P OR Q",
    "Negation": "NOT P",
    "Implication": "P -> Q",
    "Biconditional": "P <-> Q",
    "Combined Formula": "(P AND Q) -> (R OR NOT S)",
    "Tautology": "P OR NOT P",
    "Contradiction": "P AND NOT P",
    "Contingency": "(P -> Q) AND P"
}

# =========================================================
# SESSION STATE
# =========================================================
if "formula_text" not in st.session_state:
    st.session_state.formula_text = EXAMPLES["Combined Formula"]

# =========================================================
# TOKENIZER
# =========================================================
TOKEN_REGEX = re.compile(
    r"""
    \s*(
        <->|
        ->|
        \(|\)|
        AND|OR|NOT|
        [A-Z][A-Z0-9_]*
    )
    """,
    re.VERBOSE
)


def tokenize(expression: str) -> List[str]:
    tokens = TOKEN_REGEX.findall(expression.upper())
    raw = re.sub(r"\s+", "", expression.upper())
    rebuilt = "".join(tokens)

    if raw != rebuilt:
        raise ValueError(
            "Invalid syntax found. Use variables like P, Q, R and operators AND, OR, NOT, ->, <->"
        )

    if not tokens:
        raise ValueError("Please enter a logical expression.")

    return tokens


def extract_variables(tokens: List[str]) -> List[str]:
    operators = {"AND", "OR", "NOT", "->", "<->", "(", ")"}
    return sorted({t for t in tokens if t not in operators})


# =========================================================
# PARSER
# =========================================================
class Parser:
    def __init__(self, tokens: List[str]):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def eat(self, expected=None):
        token = self.current()
        if token is None:
            raise ValueError("Unexpected end of expression.")
        if expected is not None and token != expected:
            raise ValueError(f"Expected '{expected}' but found '{token}'.")
        self.pos += 1
        return token

    def parse(self):
        node = self.parse_biconditional()
        if self.current() is not None:
            raise ValueError(f"Unexpected token '{self.current()}'.")
        return node

    def parse_biconditional(self):
        node = self.parse_implication()
        while self.current() == "<->":
            op = self.eat()
            right = self.parse_implication()
            node = {"type": "binary", "op": op, "left": node, "right": right}
        return node

    def parse_implication(self):
        node = self.parse_or()
        while self.current() == "->":
            op = self.eat()
            right = self.parse_or()
            node = {"type": "binary", "op": op, "left": node, "right": right}
        return node

    def parse_or(self):
        node = self.parse_and()
        while self.current() == "OR":
            op = self.eat()
            right = self.parse_and()
            node = {"type": "binary", "op": op, "left": node, "right": right}
        return node

    def parse_and(self):
        node = self.parse_not()
        while self.current() == "AND":
            op = self.eat()
            right = self.parse_not()
            node = {"type": "binary", "op": op, "left": node, "right": right}
        return node

    def parse_not(self):
        if self.current() == "NOT":
            self.eat("NOT")
            child = self.parse_not()
            return {"type": "unary", "op": "NOT", "child": child}
        return self.parse_primary()

    def parse_primary(self):
        token = self.current()

        if token == "(":
            self.eat("(")
            node = self.parse_biconditional()
            self.eat(")")
            return node

        if token is None:
            raise ValueError("Unexpected end of expression.")

        if re.fullmatch(r"[A-Z][A-Z0-9_]*", token) and token not in {"AND", "OR", "NOT"}:
            self.eat()
            return {"type": "var", "name": token}

        raise ValueError(f"Invalid token '{token}'.")


# =========================================================
# LOGIC EVALUATION
# =========================================================
def format_node(node) -> str:
    if node["type"] == "var":
        return node["name"]
    if node["type"] == "unary":
        return f"NOT {format_node(node['child'])}"
    left = format_node(node["left"])
    right = format_node(node["right"])
    return f"({left} {node['op']} {right})"


def apply_operator(op: str, left: bool, right: bool) -> bool:
    if op == "AND":
        return left and right
    if op == "OR":
        return left or right
    if op == "->":
        return (not left) or right
    if op == "<->":
        return left == right
    raise ValueError(f"Unsupported operator: {op}")


def evaluate_ast(node, assignment: Dict[str, bool], steps: List[str]) -> bool:
    if node["type"] == "var":
        value = assignment[node["name"]]
        steps.append(f"{node['name']} = {value}")
        return value

    if node["type"] == "unary":
        child_value = evaluate_ast(node["child"], assignment, steps)
        result = not child_value
        steps.append(f"NOT {child_value} = {result}")
        return result

    left_value = evaluate_ast(node["left"], assignment, steps)
    right_value = evaluate_ast(node["right"], assignment, steps)
    result = apply_operator(node["op"], left_value, right_value)
    steps.append(f"({left_value} {node['op']} {right_value}) = {result}")
    return result


def generate_truth_table(ast, variables: List[str]) -> pd.DataFrame:
    rows = []
    for values in itertools.product([False, True], repeat=len(variables)):
        assignment = dict(zip(variables, values))
        steps = []
        result = evaluate_ast(ast, assignment, steps)
        row = {var: assignment[var] for var in variables}
        row["Result"] = result
        rows.append(row)
    return pd.DataFrame(rows)


def classify_formula(df: pd.DataFrame) -> str:
    results = df["Result"].tolist()
    if all(results):
        return "Tautology"
    if not any(results):
        return "Contradiction"
    return "Contingency"


# =========================================================
# HEADER
# =========================================================
st.markdown('<div class="main-title">🧠 Propositional Logic Simulator</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Enter a propositional logic expression, assign truth values, evaluate the formula, and generate a full truth table.</div>',
    unsafe_allow_html=True
)

# =========================================================
# TOP CONTROL ROW
# =========================================================
control_left, control_mid, control_right = st.columns([2.2, 1.2, 1.1], gap="medium")

with control_left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Formula Input</div>', unsafe_allow_html=True)

    formula_text = st.text_input(
        "Enter Formula",
        value=st.session_state.formula_text,
        placeholder="Example: (P AND Q) -> (R OR NOT S)"
    )
    st.session_state.formula_text = formula_text

    st.markdown(
        """
        <div class="small-note">
        Supported operators: <b>AND</b>, <b>OR</b>, <b>NOT</b>, <b>-></b>, <b><-></b><br>
        Example: <code>(P AND Q) -> (R OR NOT S)</code>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown('</div>', unsafe_allow_html=True)

with control_mid:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Examples</div>', unsafe_allow_html=True)

    example_name = st.selectbox("Choose Example", list(EXAMPLES.keys()))
    if st.button("Load Example", use_container_width=True, type="primary"):
        st.session_state.formula_text = EXAMPLES[example_name]
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

with control_right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Actions</div>', unsafe_allow_html=True)

    if st.button("Clear Formula", use_container_width=True):
        st.session_state.formula_text = ""
        st.rerun()

    if st.button("Reset App", use_container_width=True):
        st.session_state.formula_text = EXAMPLES["Combined Formula"]
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# PARSE EXPRESSION
# =========================================================
ast = None
variables = []
parse_error = None

if formula_text.strip():
    try:
        tokens = tokenize(formula_text)
        variables = extract_variables(tokens)
        parser = Parser(tokens)
        ast = parser.parse()
    except Exception as e:
        parse_error = str(e)

if parse_error:
    st.markdown(f'<div class="bad-box">Syntax Error: {parse_error}</div>', unsafe_allow_html=True)

# =========================================================
# MAIN DASHBOARD
# =========================================================
if ast and not parse_error:
    left_col, center_col, right_col = st.columns([1.0, 1.25, 1.1], gap="large")

    # -------------------------
    # LEFT: VARIABLE ASSIGNMENT
    # -------------------------
    with left_col:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Variable Assignment</div>', unsafe_allow_html=True)

        assignment = {}
        for var in variables:
            assignment[var] = st.toggle(var, value=False)

        st.markdown('</div>', unsafe_allow_html=True)

        steps = []
        result = evaluate_ast(ast, assignment, steps)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Evaluation Result</div>', unsafe_allow_html=True)

        if result:
            st.markdown('<div class="good-box">The formula evaluates to TRUE.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="bad-box">The formula evaluates to FALSE.</div>', unsafe_allow_html=True)

        st.markdown(
            f"<div class='small-note'><b>Parsed Formula:</b> {format_node(ast)}</div>",
            unsafe_allow_html=True
        )
        st.markdown('</div>', unsafe_allow_html=True)

    # -------------------------
    # CENTER: TRUTH TABLE
    # -------------------------
    with center_col:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Truth Table</div>', unsafe_allow_html=True)

        df = generate_truth_table(ast, variables)
        classification = classify_formula(df)

        st.dataframe(df, use_container_width=True)

        if classification == "Tautology":
            st.markdown('<div class="good-box">Formula Type: Tautology (always true)</div>', unsafe_allow_html=True)
        elif classification == "Contradiction":
            st.markdown('<div class="bad-box">Formula Type: Contradiction (always false)</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-box">Formula Type: Contingency (sometimes true, sometimes false)</div>', unsafe_allow_html=True)

        csv_data = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Truth Table CSV",
            data=csv_data,
            file_name="truth_table.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.markdown('</div>', unsafe_allow_html=True)

    # -------------------------
    # RIGHT: EXPLANATION
    # -------------------------
    with right_col:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Step-by-Step Explanation</div>', unsafe_allow_html=True)

        for step in steps:
            st.write("•", step)

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Operator Help</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="help-box">
        <b>AND</b> → true only if both sides are true<br><br>
        <b>OR</b> → true if at least one side is true<br><br>
        <b>NOT</b> → reverses truth value<br><br>
        <b>P -> Q</b> → false only when P is true and Q is false<br><br>
        <b>P <-> Q</b> → true when both sides have the same truth value
        </div>
        """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="info-box">Enter a valid formula to start the simulation.</div>', unsafe_allow_html=True)

st.markdown(
    '<div class="footer-note">Built with Python + Streamlit for university assignment and local VS Code use.</div>',
    unsafe_allow_html=True
)
