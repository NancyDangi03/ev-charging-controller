import pandas as pd
import streamlit as st

from experiments import RULES, summarize, average_results
from history import run_with_history, vans_table

st.set_page_config(page_title="EV Charging Controller", layout="wide")
st.title("EV Charging Controller")
st.caption("Simulation of 8 random vans. Battery levels, arrival times and charging speed "
           "are simulated assumptions, not real measurements. Time is in minutes after midnight (300 = 05:00).")

# ---- sidebar controls ----
st.sidebar.header("Settings")
rule_name = st.sidebar.selectbox("Rule", list(RULES.keys()), index=3)
num_chargers = st.sidebar.slider("Number of plugs", 1, 6, 3)
use_limit = st.sidebar.checkbox("Use a station power limit", value=False)
limit_kw = None
if use_limit:
    limit_kw = st.sidebar.slider("Station limit (kW)", 7, 42, 14, step=7)
share_mode = st.sidebar.selectbox("How to share limited power", ["equal", "priority"])
seed = st.sidebar.number_input("Day (random seed)", min_value=0, max_value=99, value=0, step=1)

# ---- run one day ----
fleet, rows, start_battery = run_with_history(int(seed), RULES[rule_name],
                                              num_chargers, limit_kw, share_mode)
under, shortfall, avg_wait = summarize(fleet)

col1, col2, col3 = st.columns(3)
col1.metric("Vans under 80%", under)
col2.metric("Total shortfall", round(shortfall, 1))
col3.metric("Average wait (min)", round(avg_wait, 1))

st.subheader("The vans")
st.dataframe(pd.DataFrame(vans_table(fleet, start_battery)), hide_index=True)

history = pd.DataFrame(rows).set_index("minute")
van_names = [v["name"] for v in fleet]

st.subheader("Battery level over the day (%)")
st.line_chart(history[van_names])

st.subheader("Station power draw (kW)")
power = history[["station_kw"]].copy()
if limit_kw is not None:
    power["limit_kw"] = limit_kw
st.line_chart(power)

# ---- compare all rules over 100 days ----
st.subheader("Compare all four rules over 100 random days")


@st.cache_data
def compare_all(chargers, limit, mode):
    table = []
    for name, rule in RULES.items():
        under_avg, short_avg, wait_avg, lowest, under_50 = average_results(
            dict(rule, station_limit_kw=limit, share_mode=mode), chargers)
        table.append({"Rule": name, "Vans under 80%": under_avg, "Shortfall": short_avg,
                      "Avg wait (min)": wait_avg, "Lowest battery": lowest,
                      "Vans under 50%": under_50})
    return table


if st.button("Run the 100-day comparison"):
    result = pd.DataFrame(compare_all(num_chargers, limit_kw, share_mode))
    st.dataframe(result, hide_index=True)
    st.bar_chart(result.set_index("Rule")["Shortfall"])