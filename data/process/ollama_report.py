"""Offline HTML view for a single question. Keep strict scoring separate from interpretation."""
import re
from html import escape
from pathlib import Path
from statistics import median
from tempfile import NamedTemporaryFile

STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f3f6fa;color:#142943;font:15px/1.5 system-ui,sans-serif}
main{max-width:1080px;margin:auto;padding:30px 20px}
header{background:#122c48;color:white;padding:22px 28px;border-radius:16px}
small{font-size:12px;letter-spacing:1.5px;font-weight:bold;color:#8de2d5}
h1{font-size:26px;margin:6px 0}p{margin:6px 0;color:#50657c}header p{color:#d8e5f3}
h2{font-size:19px;margin:0}section{background:white;border:1px solid #dde5ef;border-radius:16px;padding:20px;margin-top:16px}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0}
.stats div{background:white;border:1px solid #dde5ef;border-radius:12px;padding:13px 18px;color:#52637a;font-size:14px}
b{display:block;color:#173552;font-size:24px;font-variant-numeric:tabular-nums}
.row{display:grid;grid-template-columns:175px 1fr 76px 145px;gap:14px;align-items:center;padding:12px 4px}
.head{font-size:13px;color:#5a7189;font-weight:600;margin-top:8px}
details{border-top:1px solid #e5ebf1}summary{cursor:pointer;list-style:none}summary::-webkit-details-marker{display:none}
summary:hover,details[open]{background:#f6f9fd}
strong{overflow-wrap:anywhere;font-size:14px}strong:before{content:'＋ ';color:#6885a3}
details[open] strong:before{content:'− '}
.bar{display:flex;align-items:center;gap:9px;font-size:13px;font-variant-numeric:tabular-nums}
.track{flex:1;background:#edf1f7;border-radius:6px}i{display:block;height:10px;border-radius:6px;background:#4478cc}
time{width:58px;text-align:right}em{font-size:13px;font-style:normal;border-radius:6px;padding:4px 9px;justify-self:start}
.ok{color:#086655;background:#d9f7ef}.warn{color:#884600;background:#fff0d6}.bad{color:#a22e40;background:#ffe4e8}
.neutral{color:#4b5c71;background:#edf1f7}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.6 system-ui;margin:0;padding:12px 16px}
footer{font-size:13px;color:#52637a;padding:14px 4px}
@media(max-width:720px){main{padding:10px}section,header{padding:14px}.stats{grid-template-columns:1fr 1fr;gap:6px}
.row{grid-template-columns:1fr 44px 110px;gap:6px}.bar{grid-row:2;grid-column:1/-1}.head{display:none}strong{font-size:13px}em{padding:4px;font-size:12px}}
@media print{body{background:white}.row{break-inside:avoid}*{print-color-adjust:exact}}
"""


def read_label(text, labels):
    """Only infer an explicit final answer or a short option. Never grade it as strict."""
    if text.upper() in labels:
        return text.upper(), True
    plain = text.replace("**", "").strip()
    match = re.search(r"(?:^|\n)(?:answer|đáp án)\s*:\s*([A-E])[.!]?\s*$", plain, re.I)
    if not match:
        match = re.fullmatch(r"([A-E])[.)](?:\s*[^\n]{0,80})?", plain, re.I)
    if match and match[1].upper() in labels:
        return match[1].upper(), False
    return "—", False


def panel(title, records, key, labels):
    replies = [r["seconds"] for r in records if r.get("answer")]
    maximum = max([0.01] + [r["seconds"] for r in records])
    items = []
    strict = correct = 0
    for r in sorted(records, key=lambda r: (not r.get("answer"), r["seconds"])):
        answer = r.get("answer", "")
        label, valid = read_label(answer, labels)
        strict += valid
        correct += valid and label == key
        if not answer:
            color, status = "bad", "Lỗi"
        elif not valid:
            color, status = "warn", "Sai định dạng"
        elif label == key:
            color, status = "ok", "Đúng"
        else:
            color, status = "bad", "Sai đáp án"
        seconds = r["seconds"]
        items.append(f"""<details><summary class="row"><strong>{escape(r['model'])}</strong>
        <span class="bar"><span class="track"><i style="width:{seconds/maximum*100:.2f}%"></i></span>
        <time>{seconds:.1f} s</time></span><span>{label}{'' if valid or label=='—' else '*'}</span>
        <em class="{color}">{status}</em></summary><pre>{escape(answer or r['error'])}</pre></details>""")
    n = len(records)
    stats = [("Có phản hồi", f"{len(replies)}/{n}"), ("Đúng định dạng", f"{strict}/{n}"),
             ("Đúng cả hai", f"{correct}/{n}"), ("Thời gian trung vị", f"{median(replies):.1f} s" if replies else "—")]
    cards = "".join(f"<div>{name}<b>{value}</b></div>" for name, value in stats)
    return f"""<section><h2>{title}</h2><div class="stats">{cards}</div>
    <p>Chọn một dòng để xem nội dung phản hồi hoặc lỗi.</p>
    <div class="row head"><span>Model</span><span>Thời gian chờ · nhanh nhất trước</span><span>Chọn</span><span>Kết quả</span></div>
    {''.join(items)}</section>"""


def report(source, prompts, key, labels, results):
    panels = []
    for index, prompt in enumerate(prompts):
        records = [turns[index] for turns in results if len(turns) > index]
        if not records:
            continue
        title = "Lượt 1 · Trả lời ban đầu" if not index else f"Lượt 2 · Kiểm tra lại ({len(records)} model đã gửi)"
        if index:
            panels.append(f"<section><h2>Lời nhắc tiếp theo</h2><pre>{escape(prompt)}</pre></section>")
        panels.append(panel(title, records, key, labels))
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Ollama · Kiểm tra một câu</title><style>{STYLE}</style></head><body><main>
    <header><small>OLLAMA / KIỂM TRA MỘT CÂU</small><h1>{escape(source)}</h1>
    <p>{escape(prompts[0]).replace(chr(10), '<br>')}</p><p>Đáp án chuẩn · {escape(key)}</p></header>
    {''.join(panels)}
    <footer>* Chữ cái suy ra từ câu trả lời dài, chỉ để đối chiếu. Dấu — nghĩa là chưa xác định được lựa chọn.
    “Đúng cả hai” yêu cầu đúng đáp án và chỉ trả lời một chữ cái.
    Thời gian chờ có thể gồm lúc nạp model. Trung vị chỉ tính các phản hồi có nội dung.
    Một câu chưa đủ để xếp hạng mô hình.</footer></main></body></html>"""


def save_report(html):
    folder = Path(__file__).resolve().parents[2] / "results" / "raw"
    folder.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", dir=folder, prefix="ollama_", suffix=".html", delete=False) as file:
        file.write(html)
    return Path(file.name)
