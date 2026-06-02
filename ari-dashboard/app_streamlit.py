import streamlit as st
import pandas as pd
from utils import get_all_users, get_user_interviews, get_interview_details
from datetime import datetime
from LLM_final_feedback import FinalFeedbackGenerator
from database.db import SessionLocal
from database.models import Interview
import os

st.set_page_config(page_title="Interview Dashboard", layout="wide")

# Mostrar logo en la parte superior
st.image("images/Logo-Second-Chance.svg", width=300)

st.title("AI Interview Report Dashboard")

# Load users from DB
users = get_all_users()
if not users:
    st.warning("No users found in the database.")
    st.stop()

# Format for display
def get_user_display(u):
    return f"{u.full_name or 'Unnamed'} ({u.email or 'No email'})"

user_options = {get_user_display(u): u.id for u in users}
selected_user = st.selectbox("Select a candidate:", list(user_options.keys()))
user_id = user_options[selected_user]

# Load user interviews
interviews = get_user_interviews(user_id)
if not interviews:
    st.info("ℹ This user has no interviews yet.")
    st.stop()

interview_map = {
    f"{i.id[:6]} | {i.status}": i
    for i in interviews
}
selected_interview_label = st.selectbox("Select an interview:", list(interview_map.keys()))
interview = interview_map[selected_interview_label]

# Interview summary header
st.markdown("### Interview Overview")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"**Candidate:** {selected_user}")
with col2:
    st.markdown(f"**Created At:** {interview.created_at.strftime('%Y-%m-%d %H:%M') if interview.created_at else 'N/A'}")
with col3:
    st.markdown(f"**Status:** `{interview.status}`")

# Get responses from DB
st.markdown("---")
st.subheader("Questions & Evaluation")

responses = get_interview_details(interview.id)
if not responses:
    st.warning("No responses found for this interview.")
    st.stop()

total_score = 0
max_score = 0
feedback_list = []

question_scores = []

for idx, (rm, ev, q) in enumerate(responses, 1):
    score = ev.score or 0
    weight = q.relevance_weight or 1
    total_score += score
    max_score += 10
    feedback_list.append(ev.llm_feedback or "—")

    question_scores.append({
        "Question": f"Q{idx}",
        "Score": float(score)
    })

    with st.expander(f"{idx}. {q.text}", expanded=False):
        st.markdown(
            f"""
            <div style='
                padding: 1rem;
                background-color: #e8f0fe;
                border-left: 5px solid #1a73e8;
                border-radius: 8px;
                color: #212529;
                font-family: "Segoe UI", sans-serif;
            '>
            <p><strong>Answer:</strong> {rm.answer_text or '*No answer provided*'}</p>
            <p><strong>Score:</strong> <code>{score}/10</code></p>
            <p><strong>Weight:</strong> <code>{weight}</code></p>
            <p><strong>Feedback:</strong> {ev.llm_feedback or '*No feedback available*'}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

# === Final Summary ===
st.markdown("---")
st.subheader("Overall Interview Report")

avg_score = float(interview.score_total or 0.0)

if interview.final_feedback:
    final_feedback = interview.final_feedback
else:
    llm_generator = FinalFeedbackGenerator()
    final_feedback = llm_generator.generate(feedback_list)
    with SessionLocal() as db:
        db.query(Interview).filter(Interview.id == interview.id).update(
            {"final_feedback": final_feedback, "status": "COMPLETED"}
        )
        db.commit()

st.markdown(
    f"""
    <div style="background-color: #ffffff; padding: 2rem; border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08); border-left: 6px solid #4A90E2;
    color: #212529; font-family: 'Segoe UI', sans-serif;">
        <h3 style='margin-top: 0;'>Final Score: <span style="color:#4A90E2">{avg_score}/100</span></h3>
        <p><strong>Questions Evaluated:</strong> {len(responses)}</p>
        <p><strong>Evaluator(s):</strong> AI & Human</p>
        <hr style="margin: 1rem 0;">
        <p style="margin-bottom: 0.5rem;"><strong>General Feedback:</strong></p>
        <div style="line-height: 1.6; text-align: justify;">
            {final_feedback}
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# ==============================
# Opciones de visualización: gráficos
# ==============================
st.markdown("---")
st.subheader("Interview Scores Visualization")

viz_option = st.radio("Select what you want to see:", ["Scores by Question", "Scores by Interview History"])

if viz_option == "Scores by Question":
    df_q = pd.DataFrame(question_scores)
    st.line_chart(df_q.set_index("Question"))

elif viz_option == "Scores by Interview History":
    scores_data = []
    for i in interviews:
        scores_data.append({
            "Interview": i.id[:6],
            "Score": float(i.score_total or 0.0),
            "Date": i.created_at.strftime('%Y-%m-%d') if i.created_at else "N/A"
        })

    df_i = pd.DataFrame(scores_data)
    st.line_chart(df_i.set_index("Interview")["Score"])
