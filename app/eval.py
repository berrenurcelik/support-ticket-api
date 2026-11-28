import json
from pathlib import Path

from app.llm import get_llm_client


def main() -> None:
    client = get_llm_client()

    with Path("eval/tickets.jsonl").open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            ticket = json.loads(line)
            result = client.classify(
                title=ticket["title"],
                description=ticket["description"],
            )

            category_correct = result.category.value == ticket["expected_category"]
            priority_correct = result.priority.value == ticket["expected_priority"]

            print(f"{line_number}. {ticket['title']}")
            print("Category correct?", category_correct)
            print("Priority correct?", priority_correct)
            print()


if __name__ == "__main__":
    main()
