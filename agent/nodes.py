import json
from agent.tool_calling import prepare_search_calls
from agent.llm import llm
from agent.state import AgentState

from agent.prompts import (
    REQUIREMENT_PROMPT,
    CLARIFICATION_PROMPT,
    SEARCH_PLAN_PROMPT,
)

from models.schemas import (
    HiringRequest,
    Clarification,
    SearchPlan,
    JobPosting,
)

from tools.jobs_api import search_jobs


# NODE 1: Understand hiring requirements

def extract_requirements(state: AgentState):

    user_request = state["user_request"]

    answers = state.get(
        "answers_given", []
    )

    questions = state.get(
        "questions_asked", []
    )

    prompt = f"""
    {REQUIREMENT_PROMPT}

    User request:
    {user_request}

    Clarification questions:
    {questions}

    Clarification answers:
    {answers}
    """

    result = llm.with_structured_output(
        HiringRequest
    ).invoke(prompt)

    return {
        "hiring_request": result
    }


# NODE 2: Check missing information

def check_clarification(state: AgentState):

    requirements = state["hiring_request"]

    prompt = f"""
    {CLARIFICATION_PROMPT}

    Hiring requirements:
    {requirements.model_dump_json()}

    Previous questions:
    {state.get("clarification_questions", [])}

    Previous answers:
    {state.get("clarification_answers", [])}
    """

    result = llm.with_structured_output(
        Clarification
    ).invoke(prompt)

    return {
        "needs_clarification": not result.is_clear,
        "clarification_questions": result.questions,
    }


# NODE 3: Generate search strategy

def create_search_plan(state: AgentState):

    requirements = state["hiring_request"]

    prompt = f"""
    {SEARCH_PLAN_PROMPT}

    Confirmed hiring requirements:
    {requirements.model_dump_json()}
    """

    plan = llm.with_structured_output(
        SearchPlan
    ).invoke(prompt)

    return {
        "search_plan": plan,
        "retry_count": 0,
    }


# NODE 4: Fetch real job postings

def fetch_jobs(state: AgentState):

    plan = state["search_plan"]
    jobs = list(state.get("postings", []))
    seen_ids = {
        job.job_id for job in jobs
    }

    errors = list(state.get("errors", []))
    target = max(
        1, min(plan.target_postings, 100)
    )

    search_calls = prepare_search_calls(plan)
    for call in search_calls:
        title = call["title"]

        remaining = target - len(jobs)

        if remaining <= 0:
            break

        result = search_jobs.invoke({
            "title": title,
            "location": call["location"],
            "country_code": call["country_code"],
            "max_days_old": call["max_days_old"],
            "target_postings": min(
                remaining,
                call["target_postings"]
            ),
        })

        if result["status"] != "success":
            errors.append(
                result.get("error", "Search failed")
            )

        for item in result.get("postings", []):

            job = JobPosting.model_validate(item)

            if job.job_id not in seen_ids:

                seen_ids.add(job.job_id)
                jobs.append(job)

            if len(jobs) >= target:
                break

    return {
        "postings": jobs,
        "errors": errors,
    }
from utils.market_analysis import analyse_market
from utils.batch_analysis import analyse_batches

def analyse_jobs(state: AgentState):

    postings = state.get("postings", [])

    # Statistical analysis

    analysis = analyse_market(postings)

    # LLM-powered contextual analysis

    batch_results = analyse_batches(
        postings,
        batch_size=50
    )

    analysis["llm_batch_analysis"] = (
        batch_results
    )

    if batch_results["errors"]:

        analysis["limitations"].append(
            "Some LLM analysis batches failed."
        )

    return {
        "market_analysis": analysis
    }

import json

from agent.llm import get_llm
from agent.prompts import REPORT_PROMPT
from models.schemas import MarketBrief


# NODE 6: Generate Market Brief

def generate_market_brief(state: AgentState):

    analysis = state.get("market_analysis", {})
    postings = state.get("postings", [])

    context = {
        "user_request": state.get("user_request", ""),
        "market_analysis": analysis,
        "assumptions": state.get("assumptions", []),
        "questions_asked": state.get(
            "questions_asked", []
        ),
        "answers_given": state.get(
            "answers_given", []
        ),
        "postings_analysed": len(postings),
        "search_retries": state.get("retry_count", 0),
    }

    llm = get_llm()

    structured_llm = llm.with_structured_output(
        MarketBrief
    )

    prompt = (
        REPORT_PROMPT
        + "\n\nUse the following market data:\n"
        + json.dumps(context, default=str)
        + "\n\nDo not invent statistics or evidence."
        + "\nClearly disclose missing data."
    )

    brief = structured_llm.invoke(prompt)

    if brief is None:
        raise ValueError("Market brief generation failed.")

    return {
        "market_brief": brief
    }
from config import MIN_POSTINGS, MAX_RETRIES


# NODE 7: Check whether enough jobs are available

def check_postings(state: AgentState):

    postings = state.get("postings", [])
    retry_count = state.get("retry_count", 0)

    if len(postings) >= MIN_POSTINGS:
        return "analyse"

    if retry_count >= MAX_RETRIES:
        return "analyse"

    return "retry"


# NODE 8: Broaden search strategy

def broaden_search(state: AgentState):

    plan = state["search_plan"]

    retry_count = state.get("retry_count", 0) + 1

    assumptions = list(
        state.get("assumptions", [])
    )

    new_plan = plan.model_copy(deep=True)

    if retry_count == 1:

        new_plan.max_days_old = max(
            plan.max_days_old, 60
        )

        assumptions.append(
            "Search expanded to at least 60 days."
        )

    elif retry_count == 2:

        new_plan.max_days_old = max(
            plan.max_days_old, 90
        )

        assumptions.append(
            "Search expanded to at least 90 days."
        )

    return {
        "search_plan": new_plan,
        "retry_count": retry_count,
        "assumptions": assumptions,
    }

from langgraph.types import interrupt


# NODE 9: Human-in-the-loop

def ask_clarification(state: AgentState):

    questions = state.get(
        "clarification_questions", []
    )

    response = interrupt({
        "type": "clarification",
        "message": (
            "Please provide additional "
            "hiring requirements."
        ),
        "questions": questions,
    })

    if isinstance(response, str):
        response = [response]

    if not isinstance(response, list):
        raise ValueError(
            "Clarification answers must be a list."
        )

    if len(response) != len(questions):
        raise ValueError(
            "Please answer all questions."
        )

    answers = [
        str(answer).strip()
        for answer in response
    ]

    return {
        "clarification_answers": answers,

        "questions_asked": (
            state.get("questions_asked", [])
            + questions
        ),

        "answers_given": (
            state.get("answers_given", [])
            + answers
        ),

        "clarification_rounds": (
            state.get("clarification_rounds", 0)
            + 1
        ),
    }


# Conditional routing

def route_clarification(state: AgentState):

    if state.get("needs_clarification", False):
        return "clarify"

    return "search"