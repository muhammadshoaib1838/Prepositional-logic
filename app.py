"""
Propositional Logic Simulator
==============================
Main application file — runs the Streamlit UI.
Author: CS Student Project
"""

import streamlit as st
import pandas as pd
import io

from logic_engine import (
    parse_expression,
    extract_variables,
    evaluate_expression,
    generate_truth_table,
    classify_expression,
    get_step_by_step,
    EXAMPLE_FORMULAS,
    OPERATOR_HELP
)

# ── Page configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Propositional Logic Simulator",
    page_icon="⊢",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Sora:wght@300;400;600;700&display=swap');

  /* ── Global ── */
  html, body, [class*="css"] {
    font-family: 'Sora', sans-serif;
    background-color: #0d1117;
    color: #e6edf3;
  }

  /* ── Hide Streamlit chrome ── */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 2rem; padding-bottom: 2rem; }

  /* ── Hero banner ── */
  .hero {
    background: linear-gradient(135deg, #161b22 0%, #1c2333 60%, #0d1117 100%);
    border: 1px solid #30363d;
    border-radius: 16px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
  }
  .hero::before {
    content: "⊢";
    position: absolute;
    right: 3rem;
    top: 50%;
    transform: translateY(-50%);
    font-size: 7rem;
    color: #1f6feb22;
    font-weight: 900;
    line-height: 1;
  }
  .hero h1 {
    font-size: 2.4rem;
    font-weight: 700;
    background: linear-gradient(90deg, #58a6ff, #79c0ff, #a5d6ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 0.4rem 0;
    letter-spacing: -0.5px;
  }
  .hero p {
    color: #8b949e;
    font-size: 1rem;
    margin: 0;
    font-weight: 300;
  }

  /* ── Section cards ── */
  .card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.2rem;
  }
  .card-title {
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #58a6ff;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
  }

  /* ── Result badges ── */
  .badge {
    display: inline-block;
    padding: 0.35rem 0.9rem;
    border-radius: 2rem;
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.5px;
  }
  .badge-true  { background:#1a4731; color:#3fb950; border:1px solid #2ea043; }
  .badge-false { background:#3d1f1f; color:#f85149; border:1px solid #da3633; }
  .badge-taut  { background:#1a3d5c; color:#58a6ff; border:1px solid #1f6feb; }
  .badge-cont  { background:#3d2d1a; color:#e3b341; border:1px solid #9e6a03; }
  .badge-contr { background:#3d1a2d; color:#f778ba; border:1px solid #c9117e; }

  /* ── Truth table ── */
  .stDataFrame { border-radius: 8px; overflow: hidden; }
  [data-testid="stDataFrame"] table {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
  }

  /* ── Step box ── */
  .step-box {
    background: #0d1117;
    border-left: 3px solid #58a6ff;
    border-radius: 0 8px 8px 0;
    padding: 0.7rem 1rem;
    margin-bottom: 0.5rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.83rem;
    color: #c9d1d9;
  }
  .step-number {
    color: #58a6ff;
    font-weight: 600;
    margin-right: 0.5rem;
  }

  /* ── Error box ── */
  .error-box {
    background: #2d1b1b;
    border: 1px solid #da3633;
    border-radius: 8px;
    padding: 0.9rem 1.2rem;
    color: #f85149;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
  }

  /* ── Example buttons ── */
  .stButton > button {
    background: #21262d;
    color: #c9d1d9;
    border: 1px solid #30363d;
    border-radius: 8px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    padding: 0.4rem 0.8rem;
    transition: all 0.15s ease;
  }
  .stButton > button:hover {
    background: #1f6feb;
    border-color: #58a6ff;
    color: #ffffff;
  }

  /* ── Input ── */
  .stTextInput > div > div > input {
    background: #0d1117 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
    color: #e6edf3 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 1rem !important;
  }
  .stTextInput > div > div > input:focus {
    border-color: #58a6ff !important;
    box-shadow: 0 0 0 3px #1f6feb33 !important;
  }

  /* ── Toggle / checkbox ── */
  .stCheckbox label { color: #c9d1d9 !important; font-size: 0.9rem; }

  /* ── Help accordion ── */
  .stExpander {
    background: #161b22 !important;
    border: 1px solid #30363d !important;
    border-radius: 10px !important;
  }

  /* ── Divider ── */
  hr { border-color: #21262d; }

  /* ── Result value big ── */
  .big-result {
    font-size: 3rem;
    font-weight: 700;
    text-align: center;
    padding: 0.5rem 0;
  }
  .big-true  { color: #3fb950; }
  .big-false { color: #f85149; }

  /* ── Operator table ── */
  .op-table th { color: #58a6ff; font-weight: 600; }
  .op-table td { color: #c9d1d9; padding: 0.3rem 0.8rem; }
</style>
""", unsafe_allow_html=True)

# ── Session state defaults ─────────────────────────────────────────────────────
if "formula" not in st.session_state:
    st.session_state.formula = ""
if "var_values" not in st.session_state:
    st.session_state.var_values = {}


# ── Helper: set formula from example button ───────────────────────────────────
def set_example(formula: str):
    st.session_state.formula = formula
    st.session_state.var_values = {}


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>Propositional Logic Simulator</h1>
  <p>Enter a logical expression, assign truth values, and explore tautologies, contradictions & truth tables.</p>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  LAYOUT — Two columns
# ══════════════════════════════════════════════════════════════════════════════
left_col, right_col = st.columns([1, 1.6], gap="large")


# ─────────────────────────────────────────────────────────────────────────────
#  LEFT COLUMN — Input + Variables + Examples
# ─────────────────────────────────────────────────────────────────────────────
with left_col:

    # ── Formula input card ──────────────────────────────────────────────────
    st.markdown('<div class="card"><div class="card-title">📝 Formula Input</div>', unsafe_allow_html=True)

    formula_input = st.text_input(
        label="Formula",
        value=st.session_state.formula,
        placeholder="e.g.  (P AND Q) -> R",
        label_visibility="collapsed",
        key="formula_input_widget",
    )
    st.session_state.formula = formula_input

    col_eval, col_clear = st.columns(2)
    with col_eval:
        evaluate_clicked = st.button("⊢  Evaluate", use_container_width=True)
    with col_clear:
        if st.button("✕  Clear", use_container_width=True):
            st.session_state.formula = ""
            st.session_state.var_values = {}
            st.rerun()

    st.markdown("""
    <div style="margin-top:0.8rem; color:#8b949e; font-size:0.78rem; line-height:1.6;">
      <strong style="color:#58a6ff;">Operators:</strong>
      AND &nbsp;|&nbsp; OR &nbsp;|&nbsp; NOT &nbsp;|&nbsp; -> &nbsp;|&nbsp; &lt;-&gt;<br>
      Use parentheses to group: <code style="background:#0d1117;padding:1px 5px;border-radius:4px;">(P AND Q) -> R</code>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Example formulas card ───────────────────────────────────────────────
    st.markdown('<div class="card"><div class="card-title">💡 Example Formulas</div>', unsafe_allow_html=True)
    for ex in EXAMPLE_FORMULAS:
        if st.button(ex["label"], key=f"ex_{ex['formula']}", use_container_width=True):
            set_example(ex["formula"])
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Variable assignment card ─────────────────────────────────────────────
    formula_text = st.session_state.formula.strip()
    if formula_text:
        parse_result = parse_expression(formula_text)
        if parse_result["ok"]:
            variables = extract_variables(parse_result["ast"])
            if variables:
                st.markdown('<div class="card"><div class="card-title">🔘 Assign Truth Values</div>', unsafe_allow_html=True)
                st.markdown('<p style="color:#8b949e;font-size:0.8rem;margin-bottom:0.8rem;">Used when evaluating for specific values (not full truth table).</p>', unsafe_allow_html=True)
                for var in sorted(variables):
                    default = st.session_state.var_values.get(var, True)
                    val = st.checkbox(f"{var}  =  True", value=default, key=f"var_{var}")
                    st.session_state.var_values[var] = val
                st.markdown('</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  RIGHT COLUMN — Results
# ─────────────────────────────────────────────────────────────────────────────
with right_col:

    if not formula_text:
        st.markdown("""
        <div class="card" style="text-align:center; padding:3rem; color:#8b949e;">
          <div style="font-size:3rem; margin-bottom:1rem;">⊢</div>
          <div style="font-size:1.1rem; font-weight:600; color:#c9d1d9;">Ready to Simulate</div>
          <div style="font-size:0.85rem; margin-top:0.4rem;">Enter a formula on the left and click Evaluate.</div>
        </div>
        """, unsafe_allow_html=True)

    else:
        parse_result = parse_expression(formula_text)

        # ── Syntax error ─────────────────────────────────────────────────────
        if not parse_result["ok"]:
            st.markdown(f"""
            <div class="error-box">
              ⚠️ <strong>Syntax Error</strong><br>
              {parse_result['error']}
            </div>
            """, unsafe_allow_html=True)

        else:
            ast = parse_result["ast"]
            variables = sorted(extract_variables(ast))

            # ── Single evaluation result ─────────────────────────────────────
            if variables:
                var_map = {v: st.session_state.var_values.get(v, True) for v in variables}
                try:
                    result = evaluate_expression(ast, var_map)
                    result_class = "big-true" if result else "big-false"
                    result_text  = "TRUE" if result else "FALSE"
                    badge_class  = "badge-true" if result else "badge-false"
                except Exception as e:
                    result = None
                    result_text = "ERROR"
                    result_class = "big-false"

                st.markdown(f"""
                <div class="card">
                  <div class="card-title">✅ Evaluation Result</div>
                  <div style="display:flex;align-items:center;gap:1.5rem;flex-wrap:wrap;">
                    <div class="big-result {result_class}">{result_text}</div>
                    <div>
                      <div style="color:#8b949e;font-size:0.8rem;margin-bottom:0.3rem;">Formula</div>
                      <code style="background:#0d1117;padding:4px 10px;border-radius:6px;color:#a5d6ff;">{formula_text}</code>
                      <div style="margin-top:0.6rem;color:#8b949e;font-size:0.8rem;">
                        Assignments: {', '.join(f"<span style='color:#c9d1d9;'>{v}={var_map[v]}</span>" for v in variables)}
                      </div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

            # ── Classification ───────────────────────────────────────────────
            if variables:
                truth_table_data = generate_truth_table(ast, variables)
                classification   = classify_expression(truth_table_data)

                badge_map = {
                    "Tautology":     ("badge-taut",  "⊤ Tautology",    "Always TRUE for all variable combinations."),
                    "Contradiction": ("badge-contr", "⊥ Contradiction", "Always FALSE for all variable combinations."),
                    "Contingency":   ("badge-cont",  "◈ Contingency",   "TRUE for some, FALSE for others."),
                }
                b_class, b_label, b_desc = badge_map[classification]

                st.markdown(f"""
                <div class="card">
                  <div class="card-title">🔍 Classification</div>
                  <span class="badge {b_class}">{b_label}</span>
                  <span style="color:#8b949e;font-size:0.85rem;margin-left:1rem;">{b_desc}</span>
                </div>
                """, unsafe_allow_html=True)

            # ── Step-by-step explanation ─────────────────────────────────────
            if variables:
                var_map = {v: st.session_state.var_values.get(v, True) for v in variables}
                steps   = get_step_by_step(ast, var_map)

                st.markdown('<div class="card"><div class="card-title">🪜 Step-by-Step Evaluation</div>', unsafe_allow_html=True)
                for i, step in enumerate(steps, 1):
                    st.markdown(f"""
                    <div class="step-box">
                      <span class="step-number">Step {i}.</span>{step}
                    </div>
                    """, unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            # ── Truth table ──────────────────────────────────────────────────
            if variables:
                st.markdown('<div class="card"><div class="card-title">📊 Truth Table</div>', unsafe_allow_html=True)

                # Build DataFrame
                rows = []
                for row in truth_table_data:
                    r = {v: ("T" if row["vars"][v] else "F") for v in variables}
                    r["Result"] = "T" if row["result"] else "F"
                    rows.append(r)

                df = pd.DataFrame(rows)

                # Colour the Result column
                def colour_result(val):
                    if val == "T":
                        return "background-color:#1a4731; color:#3fb950; font-weight:600;"
                    return "background-color:#3d1f1f; color:#f85149; font-weight:600;"

                styled = df.style.applymap(colour_result, subset=["Result"])
                st.dataframe(styled, use_container_width=True, hide_index=True)

                # Download button
                csv_buf = io.StringIO()
                df.to_csv(csv_buf, index=False)
                st.download_button(
                    label="⬇  Download Truth Table as CSV",
                    data=csv_buf.getvalue(),
                    file_name="truth_table.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
                st.markdown('</div>', unsafe_allow_html=True)

            elif not variables:
                # No variables — constant expression
                try:
                    result = evaluate_expression(ast, {})
                    st.markdown(f"""
                    <div class="card">
                      <div class="card-title">✅ Result (Constant Expression)</div>
                      <div class="big-result {'big-true' if result else 'big-false'}">{'TRUE' if result else 'FALSE'}</div>
                    </div>
                    """, unsafe_allow_html=True)
                except Exception as e:
                    st.markdown(f'<div class="error-box">⚠️ {e}</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
#  HELP SECTION — full width below
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
with st.expander("📚  Operator Reference & Help", expanded=False):
    cols = st.columns(2)
    half = len(OPERATOR_HELP) // 2

    for i, op in enumerate(OPERATOR_HELP):
        col = cols[0] if i < half else cols[1]
        col.markdown(f"""
        <div style="background:#0d1117;border:1px solid #21262d;border-radius:8px;padding:0.9rem 1.2rem;margin-bottom:0.7rem;">
          <div style="color:#58a6ff;font-weight:700;font-family:'JetBrains Mono',monospace;font-size:1rem;">{op['symbol']}  <span style="color:#c9d1d9;font-size:0.9rem;">{op['name']}</span></div>
          <div style="color:#8b949e;font-size:0.82rem;margin-top:0.3rem;">{op['description']}</div>
          <div style="color:#a5d6ff;font-family:'JetBrains Mono',monospace;font-size:0.8rem;margin-top:0.4rem;">Example: <code style="background:#161b22;padding:2px 6px;border-radius:4px;">{op['example']}</code></div>
          <div style="color:#3fb950;font-size:0.78rem;margin-top:0.2rem;">{op['truth_rule']}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background:#1a3d5c22;border:1px solid #1f6feb44;border-radius:8px;padding:0.9rem 1.2rem;margin-top:0.5rem;">
      <div style="color:#79c0ff;font-weight:600;margin-bottom:0.4rem;">🖊️ Syntax Tips</div>
      <ul style="color:#8b949e;font-size:0.83rem;margin:0;padding-left:1.2rem;line-height:2;">
        <li>Variables must be <strong>single letters or words starting with a capital</strong> (e.g. P, Q, Rain)</li>
        <li>Operators: <code>AND</code>, <code>OR</code>, <code>NOT</code>, <code>-></code> (implies), <code>&lt;-&gt;</code> (biconditional)</li>
        <li>Use parentheses to control grouping: <code>(P OR Q) AND R</code></li>
        <li>NOT applies to the immediately following atom: <code>NOT P</code> or <code>NOT (P AND Q)</code></li>
        <li>Operator keywords are case-insensitive: <code>and</code> = <code>AND</code></li>
      </ul>
    </div>
    """, unsafe_allow_html=True)
