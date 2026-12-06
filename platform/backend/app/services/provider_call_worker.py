"""One-shot HTTP transport used so AgentOS can terminate a local provider wait."""

import json
import sys

import httpx


def main() -> None:
    request = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    try:
        response = httpx.post(request["url"], **request["kwargs"])
        result = {"status_code": response.status_code, "body": response.text}
    except Exception as exc:
        # Do not return request headers, URLs, or bodies in errors.
        result = {"error": type(exc).__name__}
    sys.stdout.write(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
