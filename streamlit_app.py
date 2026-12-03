import random
import time

import streamlit as st

MODES = {
    "Cadet": (180, 5),
    "Agent": (120, 4),
    "Expert": (75, 3),
}

st.set_page_config(page_title="Cyber Escape", page_icon="🔐", layout="centered")
st.markdown("""
<style>
.stApp { background: radial-gradient(ellipse at top, #163443 0%, #0a1923 45%, #07121a 100%); color: #edf9ff; }
:root { color-scheme: dark; }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] { max-width: 720px; }
.stButton button, .stFormSubmitButton button { min-height: 46px; }
</style>
""", unsafe_allow_html=True)
st.title("Cyber Escape")
st.caption("THE LOCKDOWN ROOM")
state = st.session_state


def new_mission(mode):
    seconds, attempts = MODES[mode]
    rng = random.SystemRandom()
    word = rng.choice(("NOVA", "ECHO", "ORBIT", "LUMEN", "PULSE"))
    start, step = rng.randint(2, 9), rng.randint(2, 5)
    symbols = dict(zip(("▲", "■", "●", "◆"), rng.sample(range(1, 10), 4)))
    order = rng.sample(list(symbols), 3)
    state.mission = {
        "mode": mode,
        "deadline": time.monotonic() + seconds,
        "attempts": attempts,
        "room": 0,
        "score": 0,
        "hint": False,
        "status": "active",
        "feedback": "",
        "rooms": [
            ("Sequence Lock",
             f"Complete the sequence: {', '.join(str(start + i * step) for i in range(4))}, ?",
             str(start + 4 * step), "The gap between neighboring numbers stays the same."),
            ("Mirror Terminal", f"Read this scrambled display from right to left: **{word[::-1]}**",
             word, "Start with the last letter and work backward."),
            ("Symbol Vault",
             "Key: " + " · ".join(f"{symbol} = {digit}" for symbol, digit in symbols.items())
             + "  \nEnter the digits for **" + " ".join(order) + "** in that order.",
             "".join(str(symbols[symbol]) for symbol in order),
             "Look up each symbol separately. Join the three digits without spaces."),
        ],
    }


def start_screen():
    st.markdown("A training simulator has sealed its exit. Solve three locks before the clock hits zero.")
    mode = st.radio("Difficulty", list(MODES), horizontal=True)
    seconds, attempts = MODES[mode]
    st.write(f"**{seconds} seconds** · **{attempts} shared attempts**")
    with st.expander("How to play"):
        st.write("Read each clue and submit an answer. A wrong answer uses one attempt. "
                 "Each lock earns 100 points, or 75 after a hint. Escaping adds one point "
                 "per whole second left. A new mission resets your score and generates fresh clues.")
    if st.button("Start mission", type="primary", width="stretch"):
        new_mission(mode)
        st.rerun()


@st.fragment(run_every=1)
def play():
    mission = state.mission
    remaining = mission["deadline"] - time.monotonic()
    if mission["status"] == "active" and remaining <= 0:
        mission["status"] = "timeout"

    if mission["status"] != "active":
        if mission["status"] == "escaped":
            st.success("Exit unlocked. You escaped!")
        elif mission["status"] == "timeout":
            st.error("Time expired. The room is still locked.")
        else:
            st.error("No attempts left. The room is still locked.")
        st.metric("Final score", mission["score"])
        if st.button("Play again", type="primary", width="stretch"):
            del state.mission
            st.rerun()
        return

    clock, attempts, score = st.columns(3)
    clock.metric("Seconds", int(remaining + 0.999))
    attempts.metric("Attempts", mission["attempts"])
    score.metric("Score", mission["score"])
    room = mission["room"]
    title, clue, solution, hint = mission["rooms"][room]
    st.progress(room / 3, text=f"Lock {room + 1} of 3")
    st.subheader(title)
    st.info(clue)
    if mission["feedback"]:
        st.warning(mission["feedback"])
    if not mission["hint"] and st.button("Reveal hint (−25 points for this lock)"):
        mission["hint"] = True
        st.rerun(scope="fragment")
    if mission["hint"]:
        st.write(hint)
    with st.form(f"lock_{room}", clear_on_submit=True):
        answer = st.text_input("Your answer", max_chars=24)
        submitted = st.form_submit_button("Unlock", type="primary", width="stretch")
    if not submitted:
        return
    remaining = mission["deadline"] - time.monotonic()
    if remaining <= 0:
        mission["status"] = "timeout"
    elif not answer.strip():
        mission["feedback"] = "Enter an answer to try the lock."
    elif answer.strip().upper() != solution:
        mission["attempts"] -= 1
        mission["feedback"] = "That answer did not unlock the room."
        if mission["attempts"] == 0:
            mission["status"] = "locked"
    else:
        mission["score"] += 75 if mission["hint"] else 100
        mission["room"] += 1
        mission["hint"] = False
        mission["feedback"] = ""
        if mission["room"] == 3:
            mission["score"] += int(remaining)
            mission["status"] = "escaped"
    st.rerun(scope="fragment")


if "mission" in state:
    play()
else:
    start_screen()
