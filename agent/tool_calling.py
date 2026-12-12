import json

from agent.llm import get_llm
from tools.jobs_api import search_jobs


def get_tool_enabled_llm():

    return get_llm().bind_tools(
        [search_jobs]
    )


def generate_tool_calls(search_plan):

    llm = get_tool_enabled_llm()

    if hasattr(search_plan, "model_dump"):
        search_plan = search_plan.model_dump()

    prompt = """
    You are a recruitment market research agent.

    Use the search_jobs tool to collect
    relevant job postings.

    Follow the supplied search plan.

    Rules:
    - Use relevant job titles.
    - Preserve the requested location.
    - Use the correct country code.
    - Do not invent job postings.
    - Generate at most 3 tool calls.
    - Do not exceed 100 postings per call.
    """

    response = llm.invoke(
        prompt
        + "\nSearch plan:\n"
        + json.dumps(search_plan)
    )

    return response.tool_calls[:3]

def validate_tool_calls(tool_calls, search_plan):

    if hasattr(search_plan, "model_dump"):
        search_plan = search_plan.model_dump()

    validated = []

    allowed_titles = {
        title.strip().lower()
        for title in search_plan["titles"]
    }

    remaining = min(
        search_plan.get("target_postings", 100),
        100
    )

    for call in tool_calls[:3]:

        if call.get("name") != "search_jobs":
            continue

        args = call.get("args", {})

        title = str(args.get("title", "")).strip()

        if title.lower() not in allowed_titles:
            continue

        if remaining <= 0:
            break

        try:
            target = min(
                max(int(args.get("target_postings", 20)), 1),
                remaining
            )
        except (ValueError, TypeError):
            continue

        validated.append({
            "title": title,
            "location": search_plan["location"],
            "country_code": search_plan["country_code"],
            "max_days_old": search_plan.get(
                "max_days_old", 30
            ),
            "target_postings": target,
        })

        remaining -= target

    return validated

def prepare_search_calls(search_plan):

    try:
        tool_calls = generate_tool_calls(search_plan)

    except Exception as error:
        print(
            "Model-driven search unavailable. "
            "Using deterministic fallback."
        )
    tool_calls = []

    validated = validate_tool_calls(
        tool_calls,
        search_plan
    )

    if validated:
        return validated

    # Deterministic fallback

    if hasattr(search_plan, "model_dump"):
        search_plan = search_plan.model_dump()

    titles = search_plan.get("titles", [])

    if not titles:
        return []

    return [{
        "title": titles[0],
        "location": search_plan["location"],
        "country_code": search_plan["country_code"],
        "max_days_old": search_plan.get(
            "max_days_old", 30
        ),
        "target_postings": min(
            search_plan.get("target_postings", 100),
            100
        ),
    }]