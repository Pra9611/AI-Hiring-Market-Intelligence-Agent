from typing import TypedDict

from models.schemas import (
    HiringRequest,
    SearchPlan,
    JobPosting,
    MarketBrief,
)


class AgentState(TypedDict, total=False):

    user_request: str

    hiring_request: HiringRequest

    needs_clarification: bool

    clarification_questions: list[str]

    clarification_answers: list[str]

    questions_asked: list[str]

    answers_given: list[str]

    clarification_rounds: int

    search_plan: SearchPlan

    postings: list[JobPosting]

    retry_count: int

    market_analysis: dict

    market_brief: MarketBrief

    assumptions: list[str]

    errors: list[str]