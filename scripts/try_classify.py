from app.llm import get_llm_client


def main() -> None:
    client = get_llm_client()
    result = client.classify(
        title="Rechnung fehlt",
        description="Ich habe keine Rechnung per Mail bekommen.",
    )
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
