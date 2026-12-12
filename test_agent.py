from uuid import uuid4
from utils.error_handler import handle_api_error
from langgraph.types import Command
from agent.graph import graph


def main():

    print("=" * 60)
    print("AI HIRING MARKET INTELLIGENCE AGENT")
    print("=" * 60)

    user_request = input(
        "\nEnter your hiring requirement: "
    ).strip()

    if not user_request:
        print("Please enter a hiring requirement.")
        return

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 50,
    }

    initial_state = {
        "user_request": user_request,
        "postings": [],
        "retry_count": 0,
        "clarification_rounds": 0,
        "clarification_questions": [],
        "clarification_answers": [],
        "questions_asked": [],
        "answers_given": [],
        "assumptions": [],
        "errors": [],
    }

    print("\nAI Agent is processing your request...")

    result = graph.invoke(
        initial_state,
        config=config
    )

    while result.get("__interrupt__"):

        interrupt_data = (
            result["__interrupt__"][0].value
        )

        questions = interrupt_data.get(
            "questions", []
        )

        answers = []

        print("\nAdditional information required:")

        for question in questions:

            answer = input(
                f"\n{question}\nAnswer: "
            ).strip()

            while not answer:
                answer = input("Please answer: ")

            answers.append(answer)

        print("\nResuming AI Agent...")

        result = graph.invoke(
            Command(resume=answers),
            config=config
        )

    print("\n" + "=" * 60)
    print("MARKET RESEARCH RESULTS")
    print("=" * 60)

    print(
        "\nJobs analysed:",
        len(result.get("postings", []))
    )

    print(
        "Search retries:",
        result.get("retry_count", 0)
    )

    if result.get("errors"):
        print("Search warnings:", result["errors"])

    brief = result.get("market_brief")

    if brief:

        print("\nFINAL MARKET BRIEF:\n")

        print(
            brief.model_dump_json(indent=2)
        )

    else:
        print("Market brief was not generated.")


if __name__ == "__main__":

    try:
        main()

    except Exception as error:

        result = handle_api_error(error)

        print("\n" + "=" * 60)
        print("AI AGENT STATUS")
        print("=" * 60)

        print("Error Type:", result["error_type"])
        print("Message:", result["message"])