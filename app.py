import json
import uuid

import pandas as pd
import streamlit as st
import plotly.express as px

from langgraph.types import Command
from agent.graph import graph
from utils.error_handler import handle_api_error


st.set_page_config(
    page_title="AI Hiring Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Session state
defaults = {
    "result": None,
    "questions": [],
    "thread_id": str(uuid.uuid4()),
    "error": None,
    "request": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def to_dict(value):
    if hasattr(value, "model_dump"):
        return value.model_dump()
    return value


def process_result(result):
    st.session_state.result = result
    st.session_state.questions = []

    interrupts = result.get("__interrupt__", [])

    if interrupts:
        payload = interrupts[0].value

        if isinstance(payload, dict):
            questions = payload.get(
                "questions",
                payload.get("clarification_questions", [])
            )
        elif isinstance(payload, list):
            questions = payload
        else:
            questions = [str(payload)]

        if not questions:
            questions = result.get(
                "clarification_questions", []
            )

        if isinstance(questions, str):
            questions = [questions]

        st.session_state.questions = questions


def run_agent(agent_input):
    config = {
        "configurable": {
            "thread_id": st.session_state.thread_id
        }
    }

    try:
        st.session_state.error = None

        with st.spinner(
            "AI agent is researching the hiring market..."
        ):
            result = graph.invoke(
                agent_input,
                config=config
            )

        process_result(result)

    except Exception as error:
        st.session_state.error = handle_api_error(error)


# Sidebar
with st.sidebar:

    st.title("Market Intelligence")

    st.caption(
        "AI-powered hiring research assistant"
    )

    st.divider()

    st.subheader("Technology Stack")

    st.markdown("""
- Google Gemini
- LangChain
- LangGraph
- Adzuna Jobs API
- Pydantic
- Streamlit
- Plotly
""")

    st.divider()

    st.subheader("Research Workflow")

    st.markdown("""
1. Understand requirements
2. Ask clarification questions
3. Generate search plan
4. Retrieve job postings
5. Analyse market data
6. Generate market brief
""")

    st.divider()

    if st.button(
        "Start New Research",
        use_container_width=True
    ):
        for key in defaults:
            st.session_state[key] = defaults[key]

        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()

    st.caption("Developed by Pramod Jojan")


# Main dashboard
st.title("AI Hiring Market Intelligence Agent")

st.markdown(
    "Transform hiring requirements into "
    "actionable, evidence-based market insights."
)

st.divider()

st.subheader("Hiring Requirements")

with st.form("hiring_form"):

    requirement = st.text_area(
        "Describe your hiring requirement",
        placeholder=(
            "Hire a Senior Data Scientist in "
            "Bangalore, India, on-site, "
            "with salary benchmarks in INR."
        ),
        height=120
    )

    submitted = st.form_submit_button(
        "Generate Market Intelligence",
        type="primary",
        use_container_width=True
    )


if submitted:

    if not requirement.strip():
        st.warning("Please enter a hiring requirement.")

    else:
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.request = requirement
        st.session_state.result = None
        st.session_state.questions = []

        run_agent({
            "user_request": requirement,
            "retry_count": 0,
            "postings": [],
            "errors": [],
            "assumptions": [],
            "clarification_answers": []
        })


# Human-in-the-loop clarification
if st.session_state.questions:

    st.divider()

    st.subheader("Additional Information Required")

    st.info(
        "The AI agent needs more information "
        "before continuing its research."
    )

    with st.form("clarification_form"):

        answers = []

        for index, question in enumerate(
            st.session_state.questions
        ):
            answer = st.text_input(
                str(question),
                key=(
                    f"answer_{st.session_state.thread_id}"
                    f"_{index}"
                )
            )

            answers.append(answer)

        resume = st.form_submit_button(
            "Continue Research",
            type="primary"
        )

    if resume:

        if all(answer.strip() for answer in answers):

            run_agent(Command(resume=answers))
            st.rerun()

        else:
            st.warning("Please answer all questions.")


# Error handling
if st.session_state.error:

    error = st.session_state.error

    st.error(
        error.get(
            "message",
            "An unexpected error occurred."
        )
    )

    st.caption(
        f"Error type: {error.get('error_type', 'Unknown')}"
    )


# Research results
result = st.session_state.result

if result and not st.session_state.questions:

    brief = result.get("market_brief")

    if brief:

        brief = to_dict(brief)

        postings = [
            to_dict(job)
            for job in result.get("postings", [])
        ]

        recommendations = brief.get(
            "recommendations", {}
        )

        outlook = brief.get(
            "hiring_outlook", {}
        )

        notes = brief.get("run_notes", {})

        st.divider()

        st.subheader("Market Research Overview")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Jobs Analysed",
            len(postings)
        )

        col2.metric(
            "Search Retries",
            result.get("retry_count", 0)
        )

        col3.metric(
            "Hiring Outlook",
            outlook.get("status", "Unavailable")
        )

        st.subheader("Executive Summary")

        st.write(
            brief.get("summary", "")
        )

        tabs = st.tabs([
            "Market Insights",
            "Salary & Skills",
            "Competitors",
            "Job Postings",
            "Run Notes"
        ])


        # Market insights
        with tabs[0]:

            for index, insight in enumerate(
                brief.get("insights", []),
                start=1
            ):

                with st.container(border=True):

                    st.markdown(
                        f"**Insight {index}**"
                    )

                    st.write(
                        insight.get("finding", "")
                    )

                    c1, c2 = st.columns(2)

                    c1.write(
                        "Confidence: "
                        + insight.get(
                            "confidence", "Unknown"
                        )
                    )

                    c2.write(
                        "Evidence count: "
                        + str(
                            insight.get(
                                "evidence_count", 0
                            )
                        )
                    )

                    with st.expander("Source Job IDs"):

                        st.write(
                            insight.get(
                                "source_job_ids", []
                            )
                        )

            st.subheader("Hiring Outlook")

            st.write(
                outlook.get("reason", "")
            )


        # Salary and skills
        with tabs[1]:

            st.subheader("Recommended Job Title")

            st.write(
                recommendations.get(
                    "suggested_title", "Unavailable"
                )
            )

            st.subheader("Salary Benchmark")

            minimum = recommendations.get("salary_min")
            maximum = recommendations.get("salary_max")

            currency = (
                recommendations.get("currency") or ""
            )

            period = recommendations.get(
                "salary_period", "annual"
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Minimum Salary",
                f"{currency} {minimum:,.0f}"
                if minimum is not None
                else "Unavailable"
            )

            c2.metric(
                "Maximum Salary",
                f"{currency} {maximum:,.0f}"
                if maximum is not None
                else "Unavailable"
            )

            st.caption(f"Salary period: {period}")

            st.subheader("Recommended Skills")

            skills = recommendations.get(
                "top_skills", []
            )

            for skill in skills:
                st.markdown(f"- {skill}")


        # Competitor analysis
        with tabs[2]:

            st.subheader("Top Hiring Companies")

            if postings:

                df = pd.DataFrame(postings)

                if "company" in df.columns:

                    companies = (
                        df["company"]
                        .dropna()
                        .value_counts()
                        .head(10)
                        .reset_index()
                    )

                    companies.columns = [
                        "Company",
                        "Job Postings"
                    ]

                    fig = px.bar(
                        companies,
                        x="Job Postings",
                        y="Company",
                        orientation="h",
                        color="Job Postings",
                        color_continuous_scale="Blues"
                    )

                    fig.update_layout(
                        yaxis={
                            "categoryorder": "total ascending"
                        }
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                    st.caption(
                        "Based on retrieved job postings, "
                        "not total company hiring activity."
                    )

            else:
                st.info("No competitor data available.")


        # Job postings
        with tabs[3]:

            st.subheader("Retrieved Job Postings")

            if postings:

                df = pd.DataFrame(postings)

                columns = [
                    "job_id",
                    "title",
                    "company",
                    "location",
                    "salary_min",
                    "salary_max",
                    "created",
                    "url"
                ]

                available = [
                    col for col in columns
                    if col in df.columns
                ]

                st.dataframe(
                    df[available],
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    "Download Job Data CSV",
                    data=df.to_csv(index=False),
                    file_name="job_postings.csv",
                    mime="text/csv"
                )

            else:
                st.info("No job postings were retrieved.")


        # Run notes
        with tabs[4]:

            st.subheader("Research Transparency")

            st.json(notes)

            if result.get("errors"):

                st.subheader("Search Errors")

                for error in result["errors"]:
                    st.warning(str(error))


        # Report export
        st.divider()

        st.download_button(
            label="Download Market Brief JSON",
            data=json.dumps(
                brief,
                indent=2,
                ensure_ascii=False,
                default=str
            ),
            file_name="market_brief.json",
            mime="application/json",
            type="primary",
            use_container_width=True
        )

    elif not st.session_state.error:

        st.warning(
            "The market brief was not generated."
        )


st.divider()

st.caption(
    "AI Hiring Market Intelligence Agent | "
    "Joveo AI Enablement Engineer Fellowship | "
    "Pramod Jojan"
)