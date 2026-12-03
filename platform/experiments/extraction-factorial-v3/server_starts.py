"""Summarize llama.cpp server starts without attributing setup time to individual calls."""
import argparse
import json
import re
from pathlib import Path


def summarize_server_log(lines):
    sessions = []
    for line in lines:
        match = re.match(r"^(?:(\d+)\.)?(\d+)\.(\d{2})\.(\d{3})\.(\d{3}) ", line)
        if match is None:
            continue
        hours, minutes, seconds, millis, micros = map(int, (x or 0 for x in match.groups()))
        timestamp = hours * 3600 + minutes * 60 + seconds + millis / 1000 + micros / 1000000
        if "load_model: loading model " in line:
            sessions.append(dict(load_started_s=timestamp, ready_s=None, load_to_ready_s=None, responses=0))
        elif sessions:
            session = sessions[-1]
            if "server_on_li: listening on" in line:
                session["ready_s"] = timestamp
                session["load_to_ready_s"] = round(timestamp - session["load_started_s"], 6)
            if "release: id " in line and "stop processing:" in line:
                session["responses"] += 1
    return sessions


def summarize_directory(directory):
    summary = {}
    for size in ("0.5B", "1.5B", "7B"):
        with (directory / (size + ".log")).open(encoding="utf8", errors="replace") as stream:
            summary[size] = summarize_server_log(stream)
        if not summary[size]:
            raise ValueError(f"No recorded model startup for {size}")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(summarize_directory(args.directory), indent=2), encoding="utf8")
