'''
import streamlit as st
import google.generativeai as genai
import pandas as pd
import requests
import os

# --------------------------
#   CONFIG
# --------------------------
# KEY MUST BE IN YOUR .streamlit/secrets.toml
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])

model = genai.GenerativeModel("gemini-1.5-flash")

# --------------------------
#   PLACEHOLDER: probability function
#   — plug Phase 2's real function here
# --------------------------
def get_blackjack_probs(player_hand, dealer_card):
    """
    Replace this stub w/ real simulation.
    Must return win, lose, push (0–100)
    """
    return {
        "win": 43,
        "lose": 49,
        "push": 8
    }

# --------------------------
#   PAGE UI
# --------------------------
st.title("♣ Blackjack Head-to-Head Advisor")
st.write("Power + math + stardust. Enter your cards below.")

# Input 1
player_hand = st.text_input("Your Hand (e.g., 'A, 7')")

# Input 2
dealer_card = st.text_input("Dealer Showing (e.g., '9')")

# Optional extra input → improves compliance with Phase 3
play_style = st.selectbox(
    "Preferred Style",
    ["Optimal", "Aggressive", "Conservative"]
)

if st.button("Analyze Hand"):
    if not player_hand or not dealer_card:
        st.warning("Please enter both your hand and the dealer card.")
        st.stop()

    # --------------------------
    #   Get stats (Phase 2 function)
    # --------------------------
    probs = get_blackjack_probs(player_hand, dealer_card)

    st.subheader("📊 Win Probabilities (est.)")
    st.write(probs)

    # --------------------------
    #   LLM Prompt
    # --------------------------
    prompt = f"""
    You are a blackjack expert trained on both card math and casino behavior.
    A player is facing the following situation:

    Player Hand: {player_hand}
    Dealer Showing: {dealer_card}

    Estimated outcome probabilities:
    • Win: {probs['win']}%
    • Lose: {probs['lose']}%
    • Push: {probs['push']}%

    The player says their style is: {play_style}

    Based on blackjack optimal strategy, card counting reasoning, and probability,
    tell the player whether to:
      - Hit
      - Stand
      - Double
      - Split

    Then explain the rationale in clear short paragraphs.

    Tone: confident, helpful, lightly poetic, fast.
    """

    with st.spinner("Consulting the blackjack cosmos…"):
        response = model.generate_content(prompt)

    st.subheader("🧠 Strategic Guidance")
    st.write(response.text)
'''