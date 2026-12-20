
import asyncio

from app.services.repository_context_service import (
    fetch_repository_documentation,
    prepare_repository_context
)


async def main():
    owner = "fastapi"
    repo = "fastapi"

    documents = await fetch_repository_documentation(
        owner,
        repo
    )

    context = prepare_repository_context(documents)

    print("\nAvailable documentation:")
    for path in context["available_files"]:
        print("-", path)

    print("\nMissing files:")
    for path in context["missing_documentation"]:
        print("-", path)

    print("\nTotal fetched files:", len(documents))
    print("\nPrepared context:")
    for document in context["documents"]:
        print(
            document["file_path"],
            "Characters:",
            len(document["content"])
        )


if __name__ == "__main__":
    asyncio.run(main())
