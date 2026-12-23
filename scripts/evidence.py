#!/usr/bin/env python3
"""Pull real tool calls, HTTP statuses and latencies for recent test chats and calls.

Usage: python3 scripts/evidence.py [how_many] [--full]
Reads BOLNA_API_KEY and BOLNA_AGENT_ID from .env. Never prints keys.
"""
import json, pathlib, statistics as st, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV = dict(l.split("=", 1) for l in (ROOT / ".env").read_text().splitlines() if "=" in l and not l.startswith("#"))
SECRETS = [v.strip() for k, v in ENV.items() if ("KEY" in k or "NUMBER" in k or "BOT" in k) and v.strip()]


def get(path):
    req = urllib.request.Request("https://api.bolna.ai/" + path, headers={"Authorization": "Bearer " + ENV["BOLNA_API_KEY"].strip()})
    return json.load(urllib.request.urlopen(req, timeout=30))


def clean(text):
    for s in SECRETS:
        text = text.replace(s, "[hidden]")
    return text


def events(obj):
    if isinstance(obj, dict):
        if "ts_ms" in obj and "kind" in obj:
            yield obj
        for v in obj.values():
            yield from events(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from events(v)


def main():
    n = int(next((a for a in sys.argv[1:] if a.isdigit()), 10))
    runs = get(f"v2/agent/{ENV['BOLNA_AGENT_ID'].strip()}/executions?page_size={n}")["data"]
    first, tool_ms = [], []
    for x in reversed(runs):
        if "user:" not in (x["transcript"] or ""):
            continue
        dbg = get(f"executions/{x['id']}/debug")
        print(f"\n### {x['created_at'][11:19]} UTC  {x['id']}  ({x.get('provider')})")
        seen = set()
        for e in sorted(events(dbg), key=lambda e: e["ts_ms"]):
            key = (e["ts_ms"], e["kind"], e.get("tool_name"), e.get("text"))
            if key in seen:
                continue
            seen.add(key)
            if e["kind"] == "function_call":
                tool_ms.append(e.get("tool_latency_ms") or 0)
                print(f"   TOOL {e['tool_name'].replace('custom_task_', '')} -> HTTP {e.get('response_status_code')} in {e.get('tool_latency_ms')} ms")
            elif e.get("text"):
                print(clean(f"   {e.get('role')}: {e['text']}"))
        for t in ((x.get("latency_data") or {}).get("llm") or {}).get("turns", []):
            if t.get("time_to_first_token"):
                first.append(t["time_to_first_token"])
    for name, v in (("Model first word", first), ("Tool response", tool_ms)):
        if v:
            v.sort()
            print(f"\n{name}: n={len(v)} median={st.median(v):.0f} ms p95={v[int(.95 * (len(v) - 1))]:.0f} ms worst={v[-1]:.0f} ms")


main()
