"""The 'Smart controller' tab for dashboard.py."""
import pandas as pd
import streamlit as st

from fleet import make_random_fleet
from smart_controller import load_models, decide, answer_key, grade, scoreboard, TIE_POINTS

# dial values the AI saw while practising
LOW_OPTIONS = [0.5, 1, 2, 5]
SHORT_OPTIONS = [0.5, 1, 2]
WAIT_OPTIONS = [0.1, 0.3, 1, 3]


@st.cache_resource
def get_models():
    return load_models()


@st.cache_data
def run_scoreboard(plugs, limit_kw, low, short, wait, _models):
    # the leading underscore tells streamlit not to try to hash the models
    return scoreboard(plugs, limit_kw, dict(low=low, shortfall=short, wait=wait), _models)


def show(seed, num_chargers, limit_kw, share_mode, runs):
    st.subheader("The smart controller picks the rule for this day")
    models = get_models()
    if models is None:
        st.error("The AI has not been trained yet. In the terminal, run "
                 "'python make_training_data.py' and then 'python train_selector.py', "
                 "then reload this page.")
        return

    st.write("Tell the controller what the station owner cares about. It looks at today's vans "
             "(plugs and power limit come from the sidebar) and picks a rule, without simulating the day.")
    c1, c2, c3 = st.columns(3)
    w_low = c1.select_slider("Vans leaving very low matter", options=LOW_OPTIONS, value=5, key="smart_low")
    w_short = c2.select_slider("Vans leaving under 80% matter", options=SHORT_OPTIONS, value=1, key="smart_short")
    w_wait = c3.select_slider("Waiting matters", options=WAIT_OPTIONS, value=0.3, key="smart_wait")
    weights = dict(low=w_low, shortfall=w_short, wait=w_wait)
    st.caption("Bigger number = the owner cares more. The AI practised on exactly these dial values.")

    fleet = make_random_fleet(seed)
    decision = decide(fleet, num_chargers, limit_kw, weights, models)
    key_name, key_costs = answer_key(fleet, num_chargers, limit_kw, weights)
    pick = decision["pick"]

    if share_mode != "equal":
        st.warning("The controller was trained with equal power sharing. The numbers on this tab use "
                   "equal sharing even though the sidebar says '" + share_mode + "'.")

    m1, m2, m3 = st.columns(3)
    m1.metric("AI selector picks", pick)
    m2.metric("Readable tree picks", decision["tree_pick"])
    m3.metric("Answer key picks", key_name)

    best_cost = min(key_costs.values())
    pick_cost = key_costs[pick]
    result = grade(pick_cost, best_cost)
    if result == "within":
        st.success("The AI's pick is within 1% of the best possible for this day (or the gap is too small to matter).")
    elif result == "close":
        st.info("Close: the AI's pick costs %.1f and the best rule costs %.1f (%.1f%% more)." % (
            pick_cost, best_cost, (pick_cost / best_cost - 1) * 100 if best_cost else 0))
    else:
        st.warning("The AI missed on this day: its pick costs %.1f and the best rule costs %.1f (%.1f%% more). "
                   "It is right on most days, not all." % (
                       pick_cost, best_cost, (pick_cost / best_cost - 1) * 100 if best_cost else 0))

    st.subheader("How each rule really does on this day")
    table = pd.DataFrame({
        "Rule": list(key_costs.keys()),
        "AI's guess: extra cost vs best": [round(decision["predicted_extra"][r], 1) for r in key_costs],
        "Real cost (answer key)": [round(key_costs[r], 1) for r in key_costs],
    })
    st.dataframe(table, hide_index=True)
    st.caption("Lower is better. The AI only guesses the first number from simple facts about the day. "
               "The answer key finds the second number by playing the whole day four times.")
    st.bar_chart(table.set_index("Rule")["Real cost (answer key)"])

    if share_mode == "equal" and pick in runs:
        under, shortfall, avg_wait = runs[pick]["summary"]
        st.subheader("The day under the AI's pick")
        a, b, c = st.columns(3)
        a.metric("Vans under 80%", under)
        b.metric("Total shortfall", round(shortfall, 1))
        c.metric("Average wait (min)", round(avg_wait, 1))

    with st.expander("Why? The facts the controller saw"):
        facts = decision["facts"]
        st.write("**Squeeze = %.2f.** Above 1 means the vans need more energy than the station can deliver, "
                 "so someone must leave short and the choice of rule matters most." % facts["squeeze"])
        st.write("**Readable tree's reasoning:**")
        for step in decision["tree_steps"]:
            st.write("- " + step)
        st.write("-> picks **" + decision["tree_pick"] + "**")
        st.caption("The readable tree is simpler and a bit less accurate than the AI selector, "
                   "which combines many small trees and is hard to read.")

    # ---------------- the 50-day scoreboard ----------------
    st.subheader("Scoreboard: how does the AI do over 50 days?")
    st.write("One day can be lucky or unlucky. This runs 50 other days (days 100 to 149) with the sliders above and the "
             "plugs and power limit from the sidebar, and grades every player against the answer key. "
             "The fixed rules ('always ...') are there so you can see whether the AI really earns its place.")
    if st.button("Run the 50-day scoreboard"):
        with st.spinner("Playing 50 days four times each..."):
            board = run_scoreboard(num_chargers, limit_kw, w_low, w_short, w_wait, models)
        table = pd.DataFrame(board["rows"])
        st.dataframe(table, hide_index=True)
        st.bar_chart(table.set_index("Player")["Extra cost vs best (%)"])

        ai = table[table["Player"] == "AI selector"].iloc[0]
        fixed = table[table["Player"].str.startswith("always")].sort_values("Extra cost vs best (%)")
        best_fixed = fixed.iloc[0]
        diff = best_fixed["Extra cost vs best (%)"] - ai["Extra cost vs best (%)"]
        if diff > 0.5:
            st.success("With these settings the AI beat every fixed rule: %.2f%% extra cost against %.2f%% for the best "
                       "fixed rule (%s)." % (ai["Extra cost vs best (%)"], best_fixed["Extra cost vs best (%)"], best_fixed["Player"]))
        elif diff >= -0.5:
            st.info("With these settings the AI only matched the best fixed rule (%s): %.2f%% against %.2f%% extra cost. "
                    "Here a fixed rule would do just as well." % (
                        best_fixed["Player"], ai["Extra cost vs best (%)"], best_fixed["Extra cost vs best (%)"]))
        else:
            st.warning("With these settings a fixed rule (%s) did better than the AI: %.2f%% against %.2f%% extra cost." % (
                best_fixed["Player"], best_fixed["Extra cost vs best (%)"], ai["Extra cost vs best (%)"]))
        st.caption("Extra cost = how much more total cost than the answer key, over the 50 days (lower is better). "
                   "'Within 1%' also counts gaps of " + str(int(TIE_POINTS)) + " cost points or less, which are too small "
                   "to matter, so these counts are slightly kinder than the exam in the README. 50 days is a small sample, "
                   "so a difference of a few tenths of a percent is just noise.")