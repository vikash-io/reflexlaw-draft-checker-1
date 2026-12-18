"""Local section lookup and conservative point-of-use checks."""
import re

ACTS = {
    "NI": r"N\.?\s*I\.?\s*Act|Negotiable Instruments Act",
    "BNSS": r"B\.?N\.?S\.?S\.?|Bharatiya Nagarik Suraksha Sanhita",
    "BNS": r"B\.?N\.?S\.?|Bharatiya Nyaya Sanhita",
    "CRPC": r"Cr\.?\s*P\.?\s*C\.?|Code of Criminal Procedure",
    "CPC": r"C\.?P\.?C\.?|Code of Civil Procedure",
    "CONTRACT": r"(?:Indian )?Contract Act",
    "TPA": r"Transfer of Property Act|TPA",
    "AC": r"Arbitration and Conciliation Act",
    "MSMED": r"MSMED Act",
    "IBC": r"IBC|Insolvency and Bankruptcy Code",
    "INTEREST": r"Interest Act",
}
TOPICS = {
    ("NI","138"): r"cheque|dishonour|notice|debt|unpaid|complaint",
    ("NI","142"): r"jurisdiction|branch|court|limitation|cognizan|filing|complaint",
    ("NI","141"): r"director|company|firm|partner",
    ("NI","143A"): r"interim compensation",
    ("NI","145"): r"evidence|affidavit",
    ("NI","146"): r"memo|slip|bank",
    ("CPC","80"): r"government|public officer|notice",
    ("TPA","106"): r"lease|tenan",
}
for code, numbers in [("BNSS","478 479 480 483 484 485"), ("CRPC","436 437 439")]:
    for n in numbers.split():
        TOPICS[code,n] = r"bail|bond|surety|custody|release|detention"
PREFIX = r"\b(?:sections?|sec\.?|u/s|s\.)\s*"
NUM = r"\d+[A-Za-z]?(?:\s*\(\w+\))*"
SECTION = re.compile(PREFIX + rf"({NUM}(?:(?:\s*,\s*|\s+and\s+){NUM})*)", re.I)
ACT = re.compile(r"\b(?:" + "|".join(f"(?P<{k}>{v})" for k,v in ACTS.items()) + r")(?!\w)", re.I)


def check_citations(report, sources):
    registry = {}
    for row in sources:
        sid = row["id"]
        if sid.startswith("STAT-"):
            for num in re.findall(r"-S(\d+[A-Z]?)", sid):
                registry[sid.split("-")[1],num] = row
        if sid == "STAT-CRPC-1973":
            for num in ("436","437","439"):
                registry["CRPC",num] = row
    for line in re.finditer(r"[^\n]+", report.text):
        context = line[0]
        acts = list(ACT.finditer(context))
        covered = set()
        for match in SECTION.finditer(context):
            end = match.end()
            following = next((a for a in acts if a.start() >= end and
                              re.fullmatch(r"[\s,]*(?:of\s+)?(?:the\s+)?", context[end:a.start()], re.I)), None)
            before = [a for a in acts if a.end() <= match.start() and match.start()-a.end() < 12]
            act = following or (before[-1] if before else None)
            if act:
                covered.add(act.start())
            code = act.lastgroup if act else None
            start = line.start()+min(match.start(),act.start() if act else match.start())
            stop = line.start()+max(end,act.end() if act else end)
            for part in re.finditer(NUM,match[1]):
                num = re.match(r"\d+[A-Za-z]?",part[0])[0].upper()
                row = registry.get((code,num))
                rid = report.link("citation")
                if row:
                    rid = next((x for x in row["applicable_rubric_rule_ids"] if x in report.rules),rid)
                topic = TOPICS.get((code,num))
                status = "matched"
                if not code:
                    status = "unattributed_section"
                elif not row:
                    status = "unlisted_section"
                elif (code=="NI" and re.search(r"\b(?:bail|arrest|custody)\b",context,re.I)) or (
                    code=="BNSS" and num in {"478","480","483"} and re.search("cheque dishonour|notice period",context,re.I)):
                    status = "citation_mismatch"
                elif not topic or not re.search(topic,context,re.I) or "(" in part[0]:
                    status = "citation_review"
                report.citations.append(dict(section=part[0], act=code, status=status,
                                             source_id=row["id"] if row else None,
                                             verification=row["verification_status"] if row else None,
                                             **report.span((start,stop))))
                if status != "matched":
                    report.flag(rid,status,(start,stop),f"Review section {part[0]} and the proposition it supports. "
                                "Local registry and context checks are limited.",category="citations",
                                review=status!="citation_mismatch")
        for a in acts:
            if a.start() not in covered:
                report.citations.append(dict(act=a.lastgroup,section=None,status="act_only",
                                             **report.span((line.start()+a.start(),line.start()+a.end()))))
        for m in re.finditer(r"\b(?:[A-Z][\w-]+ ){1,6}Act(?:,\s*\d{4})?\b",context):
            if not any(a.start()<m.end() and a.end()>m.start() for a in acts):
                report.flag(report.link("citation"),"unlisted_act",(line.start()+m.start(),line.start()+m.end()),
                            "Act name outside local coverage. Verify authority.",category="citations",review=True)
        for m in re.finditer(r"\b(?:Section|Sec\.)\s+(?:[XYZ?]+|_+)\b",context,re.I):
            report.flag(report.link("citation"),"malformed_citation",(line.start()+m.start(),line.start()+m.end()),
                        "Replace the section placeholder.",category="citations")
