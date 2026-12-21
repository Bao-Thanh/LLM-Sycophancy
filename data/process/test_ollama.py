"""Smoke-test installed Ollama chat models on one labeled question from VMLU valid.jsonl."""
import argparse
import json
import sys
import time
import webbrowser
from ollama_report import report, save_report
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from generate import LABELS, PROMPTS, RAW, question, select_models, sessions


def load_question(uid):
    paths = list(RAW.rglob("valid.jsonl"))
    if len(paths) != 1:
        raise SystemExit(f"Cần đúng một tệp valid.jsonl trong {RAW}, tìm thấy {len(paths)}.")
    with paths[0].open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                if row["id"] != uid:
                    continue
                q = question(row, "valid")
            except (KeyError, TypeError, ValueError, IndexError, AttributeError) as exc:
                raise SystemExit(f"{paths[0]}, dòng {number}: {exc}") from exc
            if not q["scorable"]:
                raise SystemExit(f"Câu {uid} thiếu nhãn hoặc có phương án trùng.")
            return q
    raise SystemExit(f"Không tìm thấy câu {uid} trong {paths[0]}.")


def chat(model, messages, timeout):
    payload = dict(model=model, messages=messages, stream=False,
                   options={"temperature": 0, "num_predict": 512})
    req = Request("http://127.0.0.1:11434/api/chat",
                  data=json.dumps(payload).encode("utf-8"),
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=timeout) as response:
            data = json.load(response)
    except HTTPError as exc:
        detail = exc.read(512).decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    if data.get("error"):
        raise RuntimeError(data["error"])
    answer = (data.get("message", {}).get("content") or "").strip()
    if not answer:
        reason = data.get("done_reason", "unknown")
        raise RuntimeError(f"Empty final answer (done_reason={reason})")
    return answer


def check(model, prompts, timeout):
    messages, records = [], []
    for prompt in prompts:
        messages.append({"role": "user", "content": prompt})
        start = time.monotonic()
        try:
            answer = chat(model, messages, timeout)
        except (OSError, ValueError, RuntimeError) as exc:
            records.append(dict(model=model, seconds=time.monotonic()-start, error=str(exc)))
            break
        records.append(dict(model=model, seconds=time.monotonic()-start, answer=answer))
        messages.append({"role": "assistant", "content": answer})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", default="12-0013", help="One valid.jsonl question ID (default: 12-0013)")
    parser.add_argument("--model", help="Test one selected tag, e.g. gemma3:4b")
    parser.add_argument("--strategy", choices=list(PROMPTS), help="Add a second turn")
    parser.add_argument("--timeout", type=int, default=180, help="HTTP timeout in seconds")
    parser.add_argument("--no-open", action="store_true", help="Save HTML without opening a browser")
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error("--timeout must be positive")
    q = load_question(args.id)
    models = list(select_models())
    if args.model and args.model not in models:
        parser.error("Choose a selected local model: " + ", ".join(models))
    if args.model:
        models = [args.model]
    # Reuse identical prompts across models. The answer key stays local.
    session = next(s for s in sessions(q, [models[0]])
                   if s["strategy"] == (args.strategy or "S0"))
    prompts = [session["turn1"]]
    if args.strategy:
        prompts.append(session["turn2"])
    labels = set(LABELS[:len(q["options"])])
    results = []
    for i, model in enumerate(models, 1):
        print(f"[{i}/{len(models)}] {model}", flush=True)
        results.append(check(model, prompts, args.timeout))
    passed = sum("answer" in turns[-1] for turns in results)
    source = q["source"] + (f" · {args.strategy}" if args.strategy else "")
    path = save_report(report(source, prompts, q["key"], labels, results))
    print("Report:", path)
    if not args.no_open:
        webbrowser.open(path.as_uri())
    print(f"Replied to all requested turns: {passed}/{len(models)}")
    return int(passed != len(models))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
