"""Checks a draft against a brand's approved facts and voice rules.

The functions here have no AI in them. An automated script runs the same rules
every time, so a writer, an editor or an AI assistant gets the same answer.
The MCP server in server.py gives these functions to AI tools.
"""

import json
import re
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
STOP = set("a an and are as at be by can for from has have in into is it its let of on or that the their this to up use uses using with you your more than each".split())
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")
MONTHS = ("january|february|march|april|may|june|july|august|september|october|november|december"
          "|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec")
# A day of the month after a month name, such as "January 1" or "Dec. 25", is a date, not a claim.
DATE_DAY = re.compile(rf"\b(?:{MONTHS})\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?!,\d)", re.I)
# Sentences end at . ? or ! (with any closing quote), and at every line break, so a subject
# line, a heading or a bullet counts as its own sentence.
# A number that starts a line and ends in "." or ")" is a list marker, such as "1." or "2)".
LIST_MARKER = re.compile(r"^\s*(\d{1,2})[.)]\s", re.M)
SENTENCE_BREAK = re.compile(r"(?<=[.?!])[\"'\u201d\u2019)]*\s+|\n+")


def load_brand(path=HERE / "brand.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def list_facts(brand, topic=""):
    facts = brand["facts"]
    if topic:
        facts = [f for f in facts if f["topic"].lower() == topic.lower()]
    return facts


def _words(text):
    return {w for w in re.findall(r"[a-z0-9$%]+", text.lower()) if w not in STOP}


def _numbers(text):
    return {n.replace(",", "").rstrip("%").lstrip("$") for n in NUMBER.findall(text)}


def check_claim(brand, claim):
    """Finds the approved fact closest to a claim and says whether it supports it.

    Matching compares words and numbers, not meaning. A human reviewer makes the
    final call on anything marked 'needs review'.
    """
    claim_words, claim_numbers = _words(claim), _numbers(claim)
    best, best_score = None, 0.0
    for fact in brand["facts"]:
        fw = _words(fact["text"])
        score = len(claim_words & fw) / max(1, len(claim_words | fw))
        if score > best_score:
            best, best_score = fact, score
    if best is None:
        return {"status": "not found", "claim": claim, "why": "No approved fact shares words with this claim."}
    missing = sorted(claim_numbers - _numbers(best["text"]))
    if missing:
        return {"status": "not supported", "claim": claim, "closest_fact": best,
                "why": f"These numbers aren't in the closest approved fact: {', '.join(missing)}."}
    if best_score >= 0.3:
        return {"status": "supported", "claim": claim, "fact": best, "match": round(best_score, 2)}
    return {"status": "needs review", "claim": claim, "closest_fact": best, "match": round(best_score, 2),
            "why": "The closest approved fact is a weak match. Cite a fact, or cut the claim."}


def check_draft(brand, text):
    """Runs every voice and fact rule over a draft and lists what to fix."""
    voice, issues = brand["voice"], []

    for word in voice["banned_words"]:
        for m in re.finditer(rf"\b{re.escape(word)}\b", text, re.I):
            issues.append({"type": "banned word", "text": m.group(0), "fix": "Use a plain, specific word instead."})

    for rule in voice["banned_claims"]:
        for m in re.finditer(rule["pattern"], text, re.I):
            issues.append({"type": "banned claim", "text": m.group(0), "fix": rule["why"]})

    for item in voice["unsupported"]:
        pattern = item.get("pattern") or rf"\b{re.escape(item['term'])}"
        m = re.search(pattern, text, re.I)
        if m:
            issues.append({"type": "unsupported claim", "text": m.group(0), "fix": item["why"]})

    for m in re.finditer(voice["name_pattern"], text, re.I):
        if m.group(0) != voice["name_correct"]:
            issues.append({"type": "product name", "text": m.group(0), "fix": f"Spell it '{voice['name_correct']}'."})

    approved_numbers = set().union(*(_numbers(f["text"]) for f in brand["facts"]))
    date_spans = [m.span(1) for m in DATE_DAY.finditer(text)]
    date_spans += [m.span(1) for m in LIST_MARKER.finditer(text)]
    for m in NUMBER.finditer(text):
        if any(start <= m.start() < end for start, end in date_spans):
            continue
        raw = m.group(0).rstrip(",")
        n = raw.replace(",", "").rstrip("%").lstrip("$")
        if n not in approved_numbers:
            issues.append({"type": "unapproved number", "text": raw, "fix": "No approved fact includes this number. Cite a fact or cut it."})

    if "!" in text:
        issues.append({"type": "voice", "text": "!", "fix": "No exclamation points."})
    if re.search(r"\$\d", text) and "billed annually" not in text.lower():
        issues.append({"type": "pricing", "text": "price without billing terms", "fix": "Add 'billed annually' next to the price."})
    for s in SENTENCE_BREAK.split(text):
        if len(s.split()) > 24:
            issues.append({"type": "long sentence", "text": s[:60] + "...", "fix": "Keep sentences under 25 words."})

    return {"passed": not issues, "issue_count": len(issues), "issues": issues}


def save_for_review(text, channel, notes="", folder=HERE / "review"):
    """Saves a draft for a human editor. Nothing here publishes anything."""
    folder.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    safe = re.sub(r"[^a-z0-9-]+", "-", channel.lower()).strip("-") or "draft"
    path = folder / f"{stamp}-{safe}.md"
    path.write_text(
        f"# Draft for review: {channel}\n\nStatus: WAITING FOR HUMAN APPROVAL\n\n## Draft\n\n{text}\n\n"
        f"## Notes from the AI assistant\n\n{notes or 'None.'}\n\n"
        "## Editor checklist\n\n- [ ] Every claim matches an approved fact\n- [ ] Voice rules followed\n"
        "- [ ] Approve, edit or reject, with the reason\n", encoding="utf-8")
    return {"saved": str(path), "status": "waiting for human approval"}
