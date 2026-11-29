import argparse
import json
import sys
from pathlib import Path

from . import applicable, ask, audit, validate
from .importer import import_directory


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "import":
        ingest = argparse.ArgumentParser(description="Import Markdown and text documents")
        ingest.add_argument("command")
        ingest.add_argument("directory", type=Path)
        ingest.add_argument("--output", type=Path, required=True)
        args = ingest.parse_args()
        report = import_directory(args.directory)
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({"output": str(args.output), "documents": len(report["documents"]), "review": report["review"]}, indent=2))
        return
    parser = argparse.ArgumentParser(description="Retrieve the document version in force on a date")
    parser.add_argument("manifest", type=Path, help="manifest JSON")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    sub.add_parser("audit")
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
    elif args.command == "audit":
        issues = audit(documents)
        result = {"status": "review_required" if issues else "clear", "issues": issues}
    else:
        result = ask(documents, args.question, args.as_of, args.topic)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
