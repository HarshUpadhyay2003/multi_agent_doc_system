from __future__ import annotations

from agents.manager import run_manager


def main() -> None:
    question = input("Enter your question: ").strip()
    if not question:
        print("No question provided.")
        return

    result = run_manager(question)

    print("\n" + "=" * 50)
    print("FINAL ANSWER")
    print("=" * 50 + "\n")

    print(result["answer"])

    print("\nSources:")
    for src in result["sources"]:
        print(f"- {src}")


if __name__ == "__main__":
    main()


