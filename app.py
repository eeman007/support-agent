import re

import streamlit as st

import agent

ASK = "Please send your order ID and phone number, for example: 102 03002222222"


def find_details(text):
    numbers = re.findall(r"\d+", text)
    phone = next((n for n in numbers if len(n) == 11 and n.startswith("03")), None)
    order_id = next((n for n in numbers if n != phone), None)
    return order_id, phone


def answer(message):
    order_id, phone = find_details(message)
    ticket = st.session_state.pop("ticket", None)
    if ticket and phone:
        agent.add_phone(ticket, phone)
        return "Thank you. Our team will contact you on this number."
    if st.session_state.waiting and (order_id or phone):
        if order_id and phone:
            st.session_state.waiting = False
            return agent.tracking_agent(order_id, phone)
        return ASK

    st.session_state.waiting = False
    choice = agent.route(message)
    if choice == "TRACK":
        if order_id and phone:
            return agent.tracking_agent(order_id, phone)
        st.session_state.waiting = True
        return ASK
    if choice == "HUMAN":
        st.session_state.ticket = agent.save_ticket(message)
        return "I have passed this to our team. Please send your phone number, for example: 03001234567"
    return agent.reply(message, choice)


st.title("Customer Support")

if "chat" not in st.session_state:
    st.session_state.chat = []
    st.session_state.waiting = False

for role, text in st.session_state.chat:
    st.chat_message(role).write(text)

message = st.chat_input("Type your message")
if message:
    st.chat_message("user").write(message)
    try:
        response = answer(message)
    except Exception as error:
        print(error)
        response = "Sorry, something went wrong. Please try again."
    st.chat_message("assistant").write(response)
    st.session_state.chat += [("user", message), ("assistant", response)]
