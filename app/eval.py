import json
from pathlib import Path

from app.llm import get_llm_client


def main() -> None:
    client = get_llm_client()
    total = 0
    correct_categories = 0
    correct_priorities = 0

    with Path("eval/tickets.jsonl").open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            ticket = json.loads(line)
            result = client.classify(
                title=ticket["title"],
                description=ticket["description"],
            )

            category_correct = result.category.value == ticket["expected_category"]
            priority_correct = result.priority.value == ticket["expected_priority"]

            total += 1
            if category_correct:
                correct_categories += 1
            if priority_correct:
                correct_priorities += 1

            print(f"{line_number}. {ticket['title']}")
            print("Category correct?", category_correct)
            print("Priority correct?", priority_correct)

            if not category_correct:
                print(
                    f"  Category mismatch: expected {ticket['expected_category']}, "
                    f"got {result.category.value}"
                )

            if not priority_correct:
                print(
                    f"  Priority mismatch: expected {ticket['expected_priority']}, "
                    f"got {result.priority.value}"
                )

            print()

    if total == 0:
        print("No tickets to evaluate.")
        return

    category_accuracy = correct_categories / total
    priority_accuracy = correct_priorities / total
    print(f"Category accuracy: {correct_categories}/{total} ({category_accuracy:.0%})")
    print(f"Priority accuracy: {correct_priorities}/{total} ({priority_accuracy:.0%})")


if __name__ == "__main__":
    main()
