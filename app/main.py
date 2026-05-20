import asyncio
import sys
from agent import run_agent


def main():
    if len(sys.argv) > 1:
        # Task from CLI arg: python main.py "Search AI news on Google"
        task = " ".join(sys.argv[1:])
    else:
        # Interactive mode
        print("Browser Agent — powered by qwen2.5:3b + LangGraph")
        print("Type 'exit' to quit.\n")
        task = input("Enter task: ").strip()
        if task.lower() == "exit":
            return

    result = asyncio.run(run_agent(task))
    print(f"\n{'='*60}")
    print(f"FINAL ANSWER:\n{result}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()