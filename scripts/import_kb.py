from collections.abc import Callable
from pathlib import Path

from app.database import get_session_factory
from app.models import ChunkORM, DocumentORM


def split_into_chunks(text: str) -> list[str]:
    chunks = []
    max_chars = 800
    overlap = 100

    for paragraph in text.split("\n\n"):
        remaining = paragraph.strip()

        while len(remaining) > max_chars:
            end = remaining.rfind(" ", 0, max_chars + 1)
            if end == -1:
                end = max_chars

            chunks.append(remaining[:end].rstrip())
            start = max(1, end - overlap)
            word_boundary = remaining.find(" ", start, end + 1)
            if word_boundary != -1:
                start = word_boundary + 1

            remaining = remaining[start:].lstrip()

        if remaining:
            chunks.append(remaining)

    return chunks


def main(embed: Callable[[str], list[float]] | None = None) -> None:
    for source in sorted(Path("data/kb").glob("*.md")):
        markdown = source.read_text(encoding="utf-8")
        heading, _, body = markdown.partition("\n")
        title = heading.removeprefix("# ").strip()

        session_factory = get_session_factory()
        with session_factory() as session:
            document = DocumentORM(title=title, source=source.as_posix())
            session.add(document)
            session.flush()
            print(f"Dokument-ID: {document.id}")

            for position, chunk in enumerate(split_into_chunks(body)):
                if embed is not None:
                    row = ChunkORM(
                        document_id=document.id,
                        text=chunk,
                        position=position,
                        embedding=embed(chunk),
                    )
                    session.add(row)
                    session.flush()
                    print(
                        f"Chunk {position}: ID {row.id}, Dokument-ID {row.document_id}"
                    )

        print(f"Titel: {title}")
        print(f"Quelle: {source.as_posix()}")
        print()


if __name__ == "__main__":
    main()
