import streamlit as st
import pandas as pd
import requests

st.title("Blackjack Hand Probability Calculator")

# checkbox for switching modes
use_api = st.checkbox("Calculate with real shoe")


#     MANUAL MODE
# =========================
if not use_api:

    st.write("Pick some cards and we'll guess your odds of winning.")

    ranks = ["2","3","4","5","6","7","8","9","10","J","Q","K","A"]


    c1, c2, c3 = st.columns(3)
    with c1:
        p1 = st.selectbox("Your 1st card:", ranks)
    with c2:
        p2 = st.selectbox("Your 2nd card:", ranks)
    with c3:
        dealer = st.selectbox("Dealer card:", ranks)

    suits = ["S","H","C"]


    def codeFor(rank, suit):
        if rank == "10":
            rank = "0"
        return rank + suit

    p1_code = codeFor(p1, suits[0])
    p2_code = codeFor(p2, suits[1])
    d_code  = codeFor(dealer, suits[2])

    st.subheader("Manual Cards")
    a,b,c = st.columns(3)

    with a:
        st.image(f"https://deckofcardsapi.com/static/img/{p1_code}.png", width=110)
    with b:
        st.image(f"https://deckofcardsapi.com/static/img/{p2_code}.png", width=110)
    with c:
        st.image(f"https://deckofcardsapi.com/static/img/{d_code}.png", width=110)

 
    def val(r):
        faces = {"J":10,"Q":10,"K":10,"A":11}
        if r in faces:
            return faces[r]
        return int(r)

    total = val(p1) + val(p2)
    if total > 21 and ("A" in [p1,p2]):
        total -= 10


    def winProb(myTotal, dealerRank):
        dVal = val(dealerRank)
        if myTotal < 12:
            return 0.25
        elif myTotal < 17:
            return 0.45 - (dVal-6)*0.03
        elif myTotal == 17:
            return 0.55 - (dVal-6)*0.025
        elif myTotal == 18:
            return 0.60 - (dVal-6)*0.02
        elif myTotal == 19:
            return 0.70 - (dVal-6)*0.015
        else:
            return 0.8 - (dVal-6)*0.01

    finalProb = winProb(total, dealer)
    finalProb = round(max(min(finalProb,0.95),0.05), 2)

    st.subheader("Your Total: " + str(total))
    st.metric("Estimated Win Chance", str(finalProb*100) + "%")

    df = pd.DataFrame({
        "Outcome":["Win","Lose"],
        "Probability":[finalProb, 1-finalProb]
    }).set_index("Outcome")

    st.bar_chart(df)

    st.info("Just an estimate, not perfect blackjack math.")

# =========================
#     SHOE MODE
# =========================
else:
    st.header("Real Shoe Mode")

    # session storage for deck
    if "deck_id" not in st.session_state:
        st.session_state.deck_id = None
        st.session_state.remaining = None

    # make a new shoe
    def newShoe():
        url = "https://deckofcardsapi.com/api/deck/new/shuffle/?deck_count=6"
        return requests.get(url).json()

    # draw from deck
    def draw(deckId, amt):
        url = f"https://deckofcardsapi.com/api/deck/{deckId}/draw/?count={amt}"
        return requests.get(url).json()

    # button to shuffle
    if st.button("Shuffle New 6-Deck Shoe"):
        r = newShoe()
        st.session_state.deck_id = r["deck_id"]
        st.session_state.remaining = r["remaining"]
        st.success("Created shoe: " + st.session_state.deck_id)

 
    if st.session_state.remaining is not None:
        st.write("Cards left:", st.session_state.remaining)


    if st.session_state.deck_id:

        if st.button("Draw 3 Cards (2 Player, 1 Dealer)"):

            pulled = draw(st.session_state.deck_id, 3)

            if not pulled["success"]:
                st.error("Couldn't draw cards.")
            else:
                cards = pulled["cards"]
                st.session_state.remaining = pulled["remaining"]

                st.subheader("Cards Drawn")
                picCols = st.columns(3)
                for i in range(3):
                    with picCols[i]:
                        st.image(cards[i]["image"], width=120)
                        st.write(cards[i]["code"])

               
                def norm(v):
                    v = v.upper()
                    if v in ["ACE","JACK","QUEEN","KING"]:
                        return v[0]
                    return v

                p1 = norm(cards[0]["value"])
                p2 = norm(cards[1]["value"])
                d1 = norm(cards[2]["value"])

              
                def val(r):
                    faces = {"J":10,"Q":10,"K":10,"A":11}
                    if r in faces:
                        return faces[r]
                    return int(r)

                t = val(p1) + val(p2)
                if t > 21 and ("A" in [p1,p2]):
                    t -= 10

                def winProb2(myTotal, dealerRank):
                    dVal = val(dealerRank)
                    if myTotal < 12:
                        return 0.25
                    elif myTotal < 17:
                        return 0.45 - (dVal-6)*0.03
                    elif myTotal == 17:
                        return 0.55 - (dVal-6)*0.025
                    elif myTotal == 18:
                        return 0.60 - (dVal-6)*0.02
                    elif myTotal == 19:
                        return 0.70 - (dVal-6)*0.015
                    else:
                        return 0.8 - (dVal-6)*0.01

                realProb = winProb2(t, d1)
                realProb = round(max(min(realProb,0.95),0.05), 2)

                st.subheader("Real Shoe Result")
                st.write("Your cards:", p1, p2, "→ total", t)
                st.write("Dealer card:", d1)

                st.metric("Win Chance", str(realProb*100) + "%")

                df2 = pd.DataFrame({
                    "Outcome":["Win","Lose"],
                    "Probability":[realProb,1-realProb]
                }).set_index("Outcome")

                st.bar_chart(df2)
    else:
        st.info("Shuffle a shoe to get started.")
