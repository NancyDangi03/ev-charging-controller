import pandas as pd
import streamlit as st

from experiments import RULES, summarize, average_results
from history import run_with_history, vans_table, clock
import smart_tab   # NEW: the "Smart controller" tab lives in its own file

st.set_page_config(page_title="EV Charging Controller", layout="wide")
st.title("EV Charging Controller")
st.caption("Simulation of 8 random vans. Battery levels, arrival times and charging speed "
           "are simulated assumptions, not real measurements. Time is in minutes after midnight (300 = 05:00).")

# ---- sidebar controls (shared by all tabs) ----
st.sidebar.header("Settings")
rule_name = st.sidebar.selectbox("Rule (for the 'One rule' tab)", list(RULES.keys()), index=3)
num_chargers = st.sidebar.slider("Number of plugs", 1, 6, 3)
use_limit = st.sidebar.checkbox("Use a station power limit", value=False)
limit_kw = None
if use_limit:
    limit_kw = st.sidebar.slider("Station limit (kW)", 7, 42, 14, step=7)
share_mode = st.sidebar.selectbox("How to share limited power", ["equal", "priority"])
seed = int(st.sidebar.number_input("Day (random seed)", min_value=0, max_value=99, value=0, step=1))


@st.cache_data
def get_run(name, seed, chargers, limit, mode):
    # runs one day under one rule and keeps everything the tabs need
    fleet, rows, start_battery, log = run_with_history(seed, RULES[name], chargers, limit, mode)
    return {"summary": summarize(fleet), "vans": vans_table(fleet, start_battery),
            "rows": rows, "log": log, "names": [v["name"] for v in fleet]}


runs = {name: get_run(name, seed, num_chargers, limit_kw, share_mode) for name in RULES}

tab_one, tab_compare, tab_inspect, tab_smart = st.tabs(
    ["One rule", "Compare the four rules", "Inspect a minute", "Smart controller"])

# ---------------- Tab 1: one rule ----------------
with tab_one:
    run = runs[rule_name]
    under, shortfall, avg_wait = run["summary"]
    col1, col2, col3 = st.columns(3)
    col1.metric("Vans under 80%", under)
    col2.metric("Total shortfall", round(shortfall, 1))
    col3.metric("Average wait (min)", round(avg_wait, 1))

    st.subheader("The vans")
    st.dataframe(pd.DataFrame(run["vans"]), hide_index=True)

    history = pd.DataFrame(run["rows"]).set_index("minute")
    st.subheader("Battery level over the day (%)")
    st.line_chart(history[run["names"]])

    st.subheader("Station power draw (kW)")
    power = history[["station_kw"]].copy()
    if limit_kw is not None:
        power["limit_kw"] = limit_kw
    st.line_chart(power)

# ---------------- Tab 2: compare ----------------
with tab_compare:
    st.subheader("The same day under all four rules")
    summary = pd.DataFrame(
        [{"Rule": name, "Vans under 80%": r["summary"][0],
          "Shortfall": round(r["summary"][1], 1), "Avg wait (min)": round(r["summary"][2], 1)}
         for name, r in runs.items()])
    st.dataframe(summary, hide_index=True)

    st.subheader("Final battery of each van (%)")
    first = runs[list(RULES.keys())[0]]["vans"]
    final = pd.DataFrame({"Start %": {v["Van"]: v["Start %"] for v in first}})
    for name, r in runs.items():
        final[name] = {v["Van"]: v["Final %"] for v in r["vans"]}
    st.dataframe(final)
    st.caption("Same vans, same arrival and departure times. Only the rule changes. "
               "Anything below 80 is a van that left short.")

    st.subheader("Battery over the day, one panel per rule")
    cols = st.columns(2)
    for i, (name, r) in enumerate(runs.items()):
        with cols[i % 2]:
            st.markdown("**" + name + "**")
            st.line_chart(pd.DataFrame(r["rows"]).set_index("minute")[r["names"]])

    st.subheader("Average over 100 random days")

    @st.cache_data
    def compare_all(chargers, limit, mode):
        table = []
        for name, rule in RULES.items():
            u, s, w, lowest, u50 = average_results(
                dict(rule, station_limit_kw=limit, share_mode=mode), chargers)
            table.append({"Rule": name, "Vans under 80%": u, "Shortfall": s,
                          "Avg wait (min)": w, "Lowest battery": lowest, "Vans under 50%": u50})
        return table

    if st.button("Run the 100-day comparison"):
        result = pd.DataFrame(compare_all(num_chargers, limit_kw, share_mode))
        st.dataframe(result, hide_index=True)
        st.bar_chart(result.set_index("Rule")["Shortfall"])

# ---------------- Tab 3: inspect a minute ----------------
with tab_inspect:
    st.subheader("What each rule sees and decides at one minute")
    minute = st.slider("Minute of the day", 300, 699, 330)
    st.write("Time: **" + clock(minute) + "**")
    cols = st.columns(4)
    for col, (name, r) in zip(cols, runs.items()):
        with col:
            st.markdown("**" + name + "**")
            table = pd.DataFrame(r["log"][minute]).sort_values("Score", ascending=False, na_position="last")
            st.dataframe(table, hide_index=True)
            st.caption("Station draw: " + str(round(r["rows"][minute - 300]["station_kw"], 1)) + " kW")
    st.caption("Score = urgency (higher is more urgent). Vans are listed most urgent first. "
               "'charging' means the van is on a plug and receiving power. FCFS ignores the score and "
               "serves by arrival order, so watch for an urgent van that is 'waiting' while a less urgent one charges.")

# ---------------- Tab 4: smart controller (NEW) ----------------
with tab_smart:
    smart_tab.show(seed, num_chargers, limit_kw, share_mode, runs)