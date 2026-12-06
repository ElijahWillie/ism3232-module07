# app.py
# Author: Elijah Willie

import streamlit as st

from agent import SupportChatbot
from database import (
    all_bookings,
    approve_request,
    bookings_by_status,
    class_ids,
    create_tables,
    reject_request,
    set_spots_left,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import NorthlineFitness

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Write text in the page. A $ is escaped so Streamlit does not read it as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Northline Fitness Studio")
choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look things up but cannot file a booking move."
)

if "bot" not in st.session_state:
    tools = NorthlineFitness(DB_FILE)
    st.session_state.bot = SupportChatbot("Jodie", INSTRUCTIONS, tools, KeywordModel())
bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])
    if st.session_state.get("handoff_reply"):
        with st.chat_message("assistant"):
            show(st.session_state.handoff_reply)
    user_message = st.chat_input(
        "Ask Jodie about the classes on a day, your booking, or moving to a different class"
    )
    if user_message:
        messages_before = len(bot.history)
        with st.spinner("Jodie is thinking..."):
            reply = bot.respond(user_message)
        if len(bot.history) == messages_before:
            st.session_state.handoff_reply = reply
        else:
            st.session_state.handoff_reply = None
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)
    if waiting == []:
        st.write("Nothing is waiting.")
    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])
        text_col.text(
            f"Request {number}: {request['booking_id']} to {request['new_class_id']}"
        )
        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()
        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Bookings")
    st.dataframe(all_bookings(DB_FILE))

    st.subheader("Bookings by status")
    st.dataframe(bookings_by_status(DB_FILE))

    st.subheader("Change the spots left in a class")
    with st.form("spots_left"):
        class_id = st.selectbox("Class", class_ids(DB_FILE))
        spots_left = st.number_input("New spots left", min_value=0, step=1)
        if st.form_submit_button("Save"):
            set_spots_left(DB_FILE, class_id, int(spots_left))
            st.session_state.notice = (
                f"Class {class_id} now has {int(spots_left)} spots left."
            )
            st.rerun()
