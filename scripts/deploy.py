#!/usr/bin/env python3
"""Create or update the Bolna agent from the files in agent/.

Usage: python3 scripts/deploy.py            create or update
       python3 scripts/deploy.py --dry-run  build and check only
Secrets are read from .env and are never printed.
"""
import json, os, re, sys, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
API = "https://api.bolna.ai/v2/agent"
TOOL_ORDER = ["verify_customer", "get_order_status", "check_warranty", "get_pickup_slots",
              "book_replacement", "raise_ticket", "transfer_to_human"]


def load_env():
    env = {}
    for line in ENV_FILE.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip("\"'")
    return env


def fill(text, env):
    """Replace ${NAME} with its .env value; stop if one is missing."""
    def value(match):
        if not env.get(match.group(1)):
            sys.exit(f"Missing {match.group(1)} in .env")
        return env[match.group(1)]
    return re.sub(r"\$\{(\w+)\}", value, text)


def build(env):
    agent = ROOT / "agent"
    config = json.loads((agent / "config.json").read_text())
    tools_config = config["tasks"][0]["tools_config"]
    for lang in tools_config["multilingual_config"]["languages"].values():
        lang["system_prompt"] = (agent / lang["system_prompt"].lstrip("@")).read_text()
    tools, params = [], {}
    for name in TOOL_ORDER:
        if name == "transfer_to_human" and not env.get("TRANSFER_NUMBER"):
            print("WARNING: TRANSFER_NUMBER is empty, so the human transfer tool is left out.")
            continue
        tool = json.loads(fill((agent / "tools" / f"{name}.json").read_text(), env))
        params[name] = tool.pop("value")
        tools.append(tool)
    tools_config["api_tools"] = {"tools": tools, "tools_params": params}
    return {"agent_config": config,
            "agent_prompts": {"task_1": {"system_prompt": (agent / "prompt.md").read_text()}}}


def send(method, url, key, body):
    request = urllib.request.Request(url, json.dumps(body).encode(), method=method, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "agent-deploy/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        sys.exit(f"Bolna refused it ({error.code}): {error.read().decode()[:1500]}")


def main():
    env = load_env()
    body = build(env)
    if "--dry-run" in sys.argv:
        print("OK. Tools:", ", ".join(t["name"] for t in body["agent_config"]["tasks"][0]["tools_config"]["api_tools"]["tools"]))
        return
    agent_id = env.get("BOLNA_AGENT_ID")
    if agent_id:
        send("PUT", f"{API}/{agent_id}", env["BOLNA_API_KEY"], body)
        print("Updated agent", agent_id)
        return
    agent_id = send("POST", API, env["BOLNA_API_KEY"], body)["agent_id"]
    text = ENV_FILE.read_text()
    if re.search(r"^BOLNA_AGENT_ID=.*$", text, re.M):
        text = re.sub(r"^BOLNA_AGENT_ID=.*$", f"BOLNA_AGENT_ID={agent_id}", text, flags=re.M)
    else:
        text += f"\nBOLNA_AGENT_ID={agent_id}\n"
    ENV_FILE.write_text(text)
    print("Created agent", agent_id, "(ID saved in .env)")


if __name__ == "__main__":
    main()
