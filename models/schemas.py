from pydantic import BaseModel, Field
from typing import Literal


class HiringRequest(BaseModel):
    role: str = ""
    location: str = ""
    country: str = ""
    seniority: str | None = None
    work_mode: str | None = None
    currency: str | None = None


class Clarification(BaseModel):
    is_clear: bool
    questions: list[str] = Field(
        default_factory=list, max_length=3
    )


class SearchPlan(BaseModel):
    titles: list[str]
    location: str
    country_code: str
    max_days_old: int = 30
    target_postings: int = 100


class JobPosting(BaseModel):
    job_id: str
    title: str
    company: str
    location: str
    description: str = ""
    salary_min: float | None = None
    salary_max: float | None = None
    salary_currency: str | None = None
    salary_period: str | None = None
    salary_is_predicted: bool = False
    created: str = ""
    url: str = ""


class Insight(BaseModel):
    finding: str
    confidence: Literal["High", "Medium", "Low"]
    evidence_count: int = Field(ge=0)
    source_job_ids: list[str] = Field(
        default_factory=list
    )


class Recommendations(BaseModel):
    suggested_title: str
    salary_min: float | None = None
    salary_max: float | None = None
    currency: str | None = None
    salary_period: str = "annual"
    top_skills: list[str]


class HiringOutlook(BaseModel):
    status: Literal[
        "Favourable",
        "Competitive",
        "Hard to fill"
    ]
    reason: str


class RunNotes(BaseModel):
    questions_asked: list[str]
    answers_given: list[str]
    postings_analysed: int
    search_retries: int
    assumptions: list[str]
    limitations: list[str]


class MarketBrief(BaseModel):
    summary: str
    insights: list[Insight]
    recommendations: Recommendations
    hiring_outlook: HiringOutlook
    run_notes: RunNotes