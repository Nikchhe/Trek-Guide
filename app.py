import streamlit as st
from answer import answer

st.title("🏔️ Nepal Trek Guide")
st.caption("Check permits, costs and safety details with official sources before you go.")

question = st.text_input("Ask about a trek")

if st.button("Ask"):
    if question.strip():
        with st.spinner("Searching the guides..."):
            st.markdown(answer(question))
    else:
        st.warning("Please type a question first.")