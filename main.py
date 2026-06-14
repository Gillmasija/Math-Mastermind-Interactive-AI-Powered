# main.py (Streamlit app using st.chat_input with deep explanations)

# Import the response generator.
# This is your abstraction layer — you can swap providers (HF, Groq, OpenAI)
# without changing the rest of the UI logic.
from hf import generate_response
# from groq import generate_response

import io                      # Used for in-memory file creation (export feature)
import streamlit as st         # Streamlit framework


# -------------------------------
# SYSTEM PROMPT (AI BEHAVIOR RULES)
# -------------------------------
# This string defines how the AI should behave for EVERY request.
# Think of it as "instructions" injected before the user’s problem.
SYSTEM_PROMPT = """You are a Math Mastermind. For every math problem:
1) Show step-by-step solution  
2) Explain reasoning  
3) Give alternate method if possible
4) Verify answer if possible  
5) Use proper notation  
6) Break complex problems into parts
Format: Problem → Steps → **Final Answer** → Concepts used. Be precise and educational."""


# -------------------------------
# AI RESPONSE FUNCTION
# -------------------------------
def math_generate(problem: str, level: str, temperature=0.1, max_tokens=1024) -> str:
    """
    This function prepares the final prompt and sends it to the LLM.

    problem     → raw user input (math question)
    level       → difficulty tag (affects how AI explains)
    temperature → controls randomness (0 = deterministic, 1 = creative)
    max_tokens  → maximum length of response
    """

    # Combine:
    # 1) System rules
    # 2) User problem
    # into one prompt string
    prompt = f"{SYSTEM_PROMPT}\n\nMath Problem ({level}): {problem}"

    # Call the external model (HF / Groq / etc.)
    # This function is assumed to return plain text
    return generate_response(prompt, temperature=temperature, max_tokens=max_tokens)


# -------------------------------
# EXPORT FUNCTION
# -------------------------------
def export_txt(history):
    """
    Converts chat history into a downloadable .txt file.

    history = [
        {"q": "...", "a": "...", "lvl": "..."},
        ...
    ]
    """

    # enumerate(history, 1) → numbering starts from 1 instead of 0
    txt = "\n\n".join([
        f"Q{i}: {h['q']}\nA{i}: {h['a']}"
        for i, h in enumerate(history, 1)
    ])

    # Convert string → bytes → file-like object
    # Streamlit download_button requires a binary-like object
    return io.BytesIO(txt.encode("utf-8"))


# -------------------------------
# MAIN UI FUNCTION
# -------------------------------
def setup_ui():

    # Configure page BEFORE any UI elements are rendered
    st.set_page_config(
        page_title="🧮 Math Mastermind",
        layout="centered"
    )

    # Static header
    st.title("🧮 Math Mastermind")
    st.write("Solve math problems in a chat-style interface.")


    # -------------------------------
    # SESSION STATE INITIALIZATION
    # -------------------------------
    # Streamlit reruns the script TOP → BOTTOM on every interaction.
    # So we must persist data manually using session_state.

    # "history" stores all chat messages
    if "history" not in st.session_state:
        st.session_state.history = []

    # "level" stores selected difficulty
    if "level" not in st.session_state:
        st.session_state.level = "Medium"
    #control bar
    c1,c2,c3=st.columns([1,2,2])
    #clear button
    if c1.button("🗑"):
        #clear the session state
        st.session_state.history=[]
        st.rerun()#update the chats
    c2.download_button(
            "📩Export",
            export_txt(st.session_state.history),
            "AI conversation.txt",
            "text/plain"
        )
    #level selector
    st.session_state.level=c3.selectbox("Level",["Easy","Medium","Hard"],index=["Easy","Medium","Hard"].index(st.session_state.level))
    #display the messages
    for message in st.session_state.history:
        with st.chat_message("user"):
            st.markdown(message["q"])
        with st.chat_message("assistant"):
            st.markdown(message["a"])
    user_input=st.chat_input("Type your question here...")
    if user_input:
        with st.chat_message("user"):
            st.markdown(user_input)
        with st.chat_message("assistant"):
            with st.spinner("Solving...."):
                answer=math_generate(user_input,st.session_state.level)
        st.markdown(answer)
        #store the conversation
        st.session_state.history.append({
            "q":user_input,
            "a":answer,
            "lvl":st.session_state.level
    })
if __name__=="__main__":
    setup_ui()