import argparse
import json
from pathlib import Path

from . import applicable, ask, validate


def main() -> None:
    parser = argparse.ArgumentParser(description="Retrieve the document version in force on a date")
    parser.add_argument("manifest", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    query = sub.add_parser("ask")
    query.add_argument("question")
    query.add_argument("--as-of", required=True)
    query.add_argument("--topic")
    timeline = sub.add_parser("timeline")
    timeline.add_argument("--as-of", required=True)
    timeline.add_argument("--topic")
    args = parser.parse_args()
    documents = json.loads(args.manifest.read_text(encoding="utf-8"))["documents"]
    if args.command == "validate":
        validate(documents)
        result = {"status": "valid", "documents": len(documents)}
    elif args.command == "timeline":
        result = applicable(documents, args.as_of, args.topic)
    else:
        result = ask(documents, args.question, args.as_of, args.topic)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
