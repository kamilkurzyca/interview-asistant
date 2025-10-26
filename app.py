import streamlit as st

# Initialize chat history in session state
if 'messages' not in st.session_state:
    st.session_state.messages = []

st.title("AI Job Interview Assistant")

# Display chat messages
for message in st.session_state.messages:
    if message['role'] == 'user':
        st.markdown(f"**You:** {message['content']}")
    else:
        st.markdown(f"**Bot:** {message['content']}")

# Input box for user message
user_input = st.text_input("Type your message:")

# Simple response function
def get_response(user_message):
    # Here you can replace with any chatbot/LLM logic
    return f"Echo: {user_message}"

# Handle user input
if user_input:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Generate bot response
    response = get_response(user_input)
    st.session_state.messages.append({"role": "bot", "content": response})
    
    # Rerun to display updated chat
    st.rerun()
