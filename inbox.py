import os

import streamlit as st
from dotenv import load_dotenv

import agent

load_dotenv()

st.title("Team Inbox")

password = st.text_input("Password", type="password")
correct = os.getenv("INBOX_PASSWORD")

if not correct:
    st.error(".env file mein INBOX_PASSWORD add karein")
    st.stop()

if password != correct:
    if password:
        st.error("Ghalat password")
    st.stop()

st.button("Refresh")

if agent.TICKETS.exists():
    st.table(agent.read_csv("tickets.csv")[::-1])
else:
    st.info("No messages yet.")