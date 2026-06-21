import argparse
from repl_agent import REPLAgent
from tui_agent import TUIAgent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="*", help="One-shot question")
    parser.add_argument("--mode", choices=["repl", "tui"], default="repl")
    parser.add_argument("--session", default="default")

    args = parser.parse_args()

    if args.question:
        question = " ".join(args.question)
        agent = REPLAgent(session_id=args.session)
        print(agent.ask(question))
        return

    if args.mode == "repl":
        agent = REPLAgent(session_id=args.session)
        agent.run()

    elif args.mode == "tui":
        app = TUIAgent(session_id=args.session)
        app.run()


if __name__ == "__main__":
    main()