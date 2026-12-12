import re
from collections import Counter
from statistics import median

from models.schemas import JobPosting


SKILLS = [
    "Python", "SQL", "Java", "JavaScript",
    "TypeScript", "C++", "Excel", "Power BI",
    "Tableau", "Machine Learning",
    "Deep Learning", "NLP", "PyTorch",
    "TensorFlow", "AWS", "Azure", "GCP",
    "Docker", "Kubernetes", "Spark",
    "Hadoop", "Kafka", "Pandas", "NumPy",
    "React", "Node.js", "FastAPI",
    "Django", "Git", "Statistics",
    "Communication", "Leadership",
    "Data Analysis", "Generative AI",
    "LLM", "LangChain", "RAG",
]


def analyse_market(postings: list[JobPosting]):

    titles = Counter()
    companies = Counter()
    skills = Counter()
    experience = Counter()

    salary_groups = {}

    reported_salary_count = 0
    predicted_salary_count = 0

    skill_evidence = {}

    for job in postings:

        if job.title:
            titles[job.title] += 1

        if job.company:
            companies[job.company] += 1

        description = job.description or ""

        # Extract skills

        for skill in SKILLS:

            pattern = (
                r"(?<!\w)"
                + re.escape(skill)
                + r"(?!\w)"
            )

            if re.search(
                pattern,
                description,
                re.IGNORECASE
            ):
                skills[skill] += 1

                skill_evidence.setdefault(
                    skill, []
                ).append(job.job_id)

        # Extract experience requirements

        matches = re.findall(
            r"\b(\d{1,2}(?:\s*[-–]\s*\d{1,2})?\+?)"
            r"\s*(?:years?|yrs?)\b",
            description,
            re.IGNORECASE
        )

        for match in set(matches):
            experience[match + " years"] += 1

        # Salary analysis

        values = [
            value for value in
            [job.salary_min, job.salary_max]
            if value is not None and value > 0
        ]

        if not values:
            continue

        if job.salary_is_predicted:
            predicted_salary_count += 1
            continue

        if not job.salary_currency:
            continue

        if job.salary_period != "annual":
            continue

        reported_salary_count += 1

        currency = job.salary_currency

        salary_groups.setdefault(
            currency, []
        ).append(sum(values) / len(values))

    # Calculate salary statistics

    salary_summary = {}

    for currency, salaries in salary_groups.items():

        salary_summary[currency] = {
            "sample_size": len(salaries),
            "minimum": round(min(salaries), 2),
            "maximum": round(max(salaries), 2),
            "median": round(median(salaries), 2),
            "average": round(
                sum(salaries) / len(salaries), 2
            ),
        }

    total = len(postings)

    top_skills = []

    for skill, count in skills.most_common(15):

        top_skills.append({
            "skill": skill,
            "count": count,
            "percentage": round(
                count / total * 100, 2
            ) if total else 0,
            "source_job_ids": skill_evidence[skill],
        })

    return {
        "total_postings": total,

        "top_job_titles": dict(
            titles.most_common(10)
        ),

        "top_companies": dict(
            companies.most_common(10)
        ),

        "top_skills": top_skills,

        "experience_requirements": dict(
            experience.most_common(10)
        ),

        "salary_statistics": salary_summary,

        "reported_salary_count":
            reported_salary_count,

        "predicted_salary_count":
            predicted_salary_count,

        "salary_coverage_percentage": round(
            reported_salary_count / total * 100,
            2
        ) if total else 0,

        "limitations": [
            "Results represent sampled job postings.",
            "Job descriptions may be incomplete.",
            "Predicted salaries are excluded.",
            "Skills are detected using keyword matching.",
            "Experience mentions require contextual review.",
            "Salary statistics use posting salary midpoints.",
        ],
    }