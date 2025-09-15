from __future__ import annotations

import sys
from rich.console import Console
from src.agent.graph import LangGraphBookingAgent


def main() -> int:
    console = Console()
    agent = LangGraphBookingAgent()
    console.print("Travel Booking Assistant. Type 'quit' to exit.")
    while True:
        console.print("\nAsk: ", end="")
        try:
            user = input().strip()
        except EOFError:
            break
        if user.lower() in {"quit", "exit"}:
            break
        result = agent.search(user)
        if result.get("need_more_info"):
            console.print(result["message"])
            continue
        if err := result.get("error"):
            console.print(f"Error: {err}")
            continue
        if result.get("flights"):
            console.print("Top flights:")
            for o in result["flights"]:
                console.print(f"- [{o['id']}] {o['summary']}")
        if result.get("hotels"):
            console.print("Top hotels:")
            for o in result["hotels"]:
                console.print(f"- [{o['id']}] {o['summary']}")
        console.print("\nType 'book <flight|hotel> <ID> [email] [phone]' to confirm.")
        cmd = input().strip()
        if cmd.startswith("book "):
            parts = cmd.split()
            if len(parts) >= 3:
                target, option_id = parts[1], parts[2]
                email = parts[3] if len(parts) >= 4 else None
                phone = parts[4] if len(parts) >= 5 else None
                conf = agent.book(target, option_id, {k: v for k, v in {"email": email, "phone": phone}.items() if v})
                if conf.get("error"):
                    console.print(f"Error: {conf['error']}")
                else:
                    console.print(conf["message"])
            else:
                console.print("Usage: book <flight|hotel> <ID> [email] [phone]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


