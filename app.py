
import streamlit as st
from src.rag_pipeline import ask_collegemate

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CollegeMate AI",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main application background */
.main {
    background-color: #f8fafc;
}

/* Main content width and spacing */
.block-container {
    max-width: 1000px;
    padding-top: 2rem;
}

/* Sidebar background */
[data-testid="stSidebar"] {
    background-color: #eef2ff;
}

/* Sidebar title - DARK NAVY */
[data-testid="stSidebar"] h1 {
    color: #142B4A !important;
    font-weight: 800 !important;
}

/* Sidebar subtitle */
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #475569 !important;
}

/* Sidebar labels */
[data-testid="stSidebar"] label {
    color: #142B4A !important;
    font-weight: 600;
}

/* Main heading */
h1 {
    color: #142B4A;
    font-weight: 800;
}

/* Chat answer styling */
.answer-card {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e2e8f0;
}

/* Sidebar information box */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    border-radius: 10px;
}

/* Chat input */
[data-testid="stChatInput"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🎓 CollegeMate AI")

    st.caption("Your College Information Assistant")

    st.divider()

    # College selection
    college = st.selectbox(
        "Select your college",
        [
            "All Colleges",
            "college_a",
            "college_b"
        ]
    )

    st.divider()

    # Clear chat button
    if st.button(
        "🗑️ Clear Chat",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()

    # Information box
    st.info(
        "Ask questions about college regulations, "
        "attendance, examinations and syllabus."
    )


# ==========================================
# MAIN APPLICATION
# ==========================================

st.title("CollegeMate AI")

st.caption(
    "Ask questions. Get answers from your college documents."
)


# ==========================================
# CHAT HISTORY INITIALIZATION
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# DISPLAY PREVIOUS MESSAGES
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        # Display sources for AI responses
        if (
            message["role"] == "assistant"
            and message.get("sources")
        ):

            with st.expander("📚 View Sources"):

                for source in message["sources"]:

                    st.write(
                        f"📄 {source['document']} | "
                        f"College: {source['college']} | "
                        f"Page: {source['page']}"
                    )


# ==========================================
# CHAT INPUT
# ==========================================

question = st.chat_input(
    "Ask anything about your college..."
)


# ==========================================
# PROCESS USER QUESTION
# ==========================================

if question:

    # Save user message
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner(
            "Searching college documents and generating answer..."
        ):

            selected_college = (
                None
                if college == "All Colleges"
                else college
            )

            try:

                result = ask_collegemate(
                    question,
                    college=selected_college
                )

                answer = result["answer"]
                sources = result["sources"]

            except Exception as error:

                answer = (
                    "Something went wrong while processing your question. "
                    "Please check that Ollama is running and your vector "
                    "store is available."
                )

                sources = []

                st.error(f"Error: {error}")

        # Display answer
        st.markdown(answer)

        # Display source references
        if sources:

            with st.expander("📚 View Sources"):

                for source in sources:

                    st.write(
                        f"📄 {source['document']} | "
                        f"College: {source['college']} | "
                        f"Page: {source['page']}"
                    )

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })
