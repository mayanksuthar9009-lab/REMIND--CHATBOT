
import streamlit as st
import os
import json
from datetime import datetime
from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

st.title("My Gemini Chatbot 🤖")
st.write("Welcome! Ask me anything.")

# Load chat history
history_file = "chat_history.json"
history = []

if os.path.exists(history_file):
    with open(history_file, "r") as file:
        data = json.load(file)

    if isinstance(data, list):
        history = data
    elif isinstance(data, dict):
        history = [data]
# Count today's questions
today = datetime.now().date()

today_count = 0

for item in history:
    if "time" in item:
        question_date = datetime.strptime(
            item["time"], "%Y-%m-%d %H:%M:%S"
        ).date()

        if question_date == today:
            today_count += 1
st.sidebar.metric("Today's Questions", today_count)

# Display last 10 questions in sidebar
st.sidebar.title("Recent Questions")
if st.sidebar.button("Clear History"):
    history = []

    with open(history_file, "w") as file:
        json.dump(history, file, indent=4)

    st.session_state.messages = []
    st.rerun()


for item in history[-10:]:
    if "query" in item:
        st.sidebar.write("• " + item["query"])
# Initialize session messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# User input
prompt = st.chat_input("Ask your question...")

if prompt:

    # Display user question
    with st.chat_message("user"):
        st.write(prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    # Generate Gemini response
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    answer = response.text

    # Display Gemini response
    with st.chat_message("assistant"):
        st.write(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    # Save conversation to JSON
    history.append({
        "query": prompt,
        "response": answer,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    with open(history_file, "w") as file:
        json.dump(history, file, indent=4)
