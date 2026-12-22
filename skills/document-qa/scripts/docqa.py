"""Command-line client for the local Document Q&A Plugin service."""
import argparse
import base64
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

FILE_LIMIT = 10 * 1024 * 1024
WAIT_SECONDS = 180
OPENER = build_opener(ProxyHandler({}))  # The service is local, so never go through a proxy.


class ClientError(Exception):
    pass


def call(server, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    request = Request(server + path, data=data, headers={"Content-Type": "application/json", "Accept-Language": "en"})
    try:
        with OPENER.open(request, timeout=120) as response:
            return json.load(response)
    except HTTPError as error:
        try:
            message = json.load(error)["error"]
        except (ValueError, KeyError, TypeError):
            message = f"HTTP {error.code}"
        raise ClientError(message) from None
    except (URLError, OSError) as error:
        raise ClientError(f"Cannot reach the service at {server}: {getattr(error, 'reason', error)}") from None
    except ValueError:
        raise ClientError("The service returned an unreadable response.") from None


def import_source(server, source, restart):
    if re.match(r"https?://", source, re.I):
        body = {"mode": "url", "url": source}
    else:
        path = Path(source).expanduser()
        if not path.is_file():
            raise ClientError(f"File not found: {path}")
        if not 0 < path.stat().st_size <= FILE_LIMIT:
            raise ClientError("The file must not be empty or larger than 10 MB.")
        body = {"mode": "file", "name": path.name, "data": base64.b64encode(path.read_bytes()).decode()}
    result = call(server, "/api/import", {**body, "restart": restart})
    task = result.get("task")
    deadline = time.monotonic() + WAIT_SECONDS
    while result.get("pending"):
        if time.monotonic() > deadline:
            raise ClientError(f"Parsing is still running (task {task}). Run the same import again to resume.")
        time.sleep(3)
        result = call(server, "/api/ocr", {"task": task})
    return summary(result)


def summary(result):
    return {key: result.get(key) for key in ("id", "title", "url", "count")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", default=os.getenv("DOCQA_URL", "http://127.0.0.1:8765"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="check the service")
    commands.add_parser("list", help="list sources in the local library")
    commands.add_parser("sample", help="load the built-in sample")
    importer = commands.add_parser("import", help="import a link or local file")
    importer.add_argument("source")
    importer.add_argument("--restart", action="store_true", help="discard a stuck task and submit again; may be billed")
    asker = commands.add_parser("ask", help="ask about an imported source")
    asker.add_argument("id")
    asker.add_argument("question")
    args = parser.parse_args()
    server = args.server.rstrip("/")
    try:
        if args.command == "status":
            result = call(server, "/api/config")
        elif args.command == "list":
            result = call(server, "/api/documents")
        elif args.command == "sample":
            result = summary(call(server, "/api/import", {"mode": "sample", "lang": "en"}))
        elif args.command == "import":
            result = import_source(server, args.source, args.restart)
        else:
            result = call(server, "/api/ask", {"id": args.id, "question": args.question})
    except ClientError as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
