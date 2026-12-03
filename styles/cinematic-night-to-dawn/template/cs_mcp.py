"""Minimal JSON-RPC client for the CoreSpeed MCP endpoint (media generation, transcription, Drive).

Auth comes from the environment, never from the command line:
  CORESPEED_API_KEY   an API key, or
  CS_TASK_TOKEN       a task token (inside a CoreSpeed session)
  CS_API_URL          optional, default https://api.corespeed.io

usage:
  python3 cs_mcp.py call <tool> '<json args>'        print the result as JSON
  python3 cs_mcp.py get <url> <local file>           download a generated file (links expire; download at once)
  python3 cs_mcp.py fetch <drive path> <local file>  download a Drive file

Python's default User-Agent gets a 403 from the endpoint, so requests send a curl-like one.
"""
import json
import os
import sys
import urllib.request

URL = os.environ.get("CS_API_URL", "https://api.corespeed.io").rstrip("/") + "/mcp"
UA = "curl/8.5.0"


def _token():
    tok = os.environ.get("CORESPEED_API_KEY") or os.environ.get("CS_TASK_TOKEN")
    if not tok:
        raise SystemExit("set CORESPEED_API_KEY or CS_TASK_TOKEN")
    return tok


def rpc(method, params, timeout=600):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {_token()}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        "User-Agent": UA,
    })
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode()
    if raw.lstrip().startswith("{"):
        return json.loads(raw)
    # server-sent events: keep the last message that carries a result or an error
    msg = None
    for block in raw.split("\n\n"):
        data = "\n".join(l[5:].lstrip() for l in block.splitlines() if l.startswith("data:"))
        if data:
            m = json.loads(data)
            if "result" in m or "error" in m:
                msg = m
    if msg is None:
        raise RuntimeError(raw[:500])
    return msg


def call(tool, args):
    """Call a tool; return its structured result (or parsed text). Raises on a tool error."""
    r = rpc("tools/call", {"name": tool, "arguments": args})
    if "error" in r:
        raise RuntimeError(json.dumps(r["error"]))
    res = r["result"]
    if res.get("isError"):
        raise RuntimeError(json.dumps(res)[:2000])
    if res.get("structuredContent"):
        return res["structuredContent"]
    text = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
    try:
        return json.loads(text)
    except ValueError:
        return {"text": text}


def first_url(out):
    """The first output file URL in a media__generate / media__get_result payload."""
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("uri", "url", "signed_url") and isinstance(v, str) and v.startswith("http"):
                    yield v
                else:
                    yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)
    return next(walk(out), None)


def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as f:
        f.write(r.read())


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "call":
        print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3])), indent=1)[:20000])
    elif cmd == "get":
        download(sys.argv[2], sys.argv[3])
        print(sys.argv[3])
    elif cmd == "fetch":
        info = call("drive__get", {"path": sys.argv[2]})
        download(first_url(info) or info["url"], sys.argv[3])
        print(sys.argv[3])
    else:
        raise SystemExit(__doc__)
