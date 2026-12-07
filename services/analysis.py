import re
from datetime import datetime

def extract_dates(text):
    pattern = r"\b(?:0?[1-9]|[12]\d|3[01])[/.-](?:0?[1-9]|1[0-2])[/.-]\d{4}\b"
    pages = []
    for m in re.finditer(r"--- Page (\d+) ---", text):
        pages.append((m.start(), int(m.group(1))))
    events = []
    for m in re.finditer(pattern, text):
        raw = m.group()
        try:
            d = datetime.strptime(re.sub(r"[-.]", "/", raw), "%d/%m/%Y")
        except ValueError:
            continue
        left = text.rfind(".", 0, m.start()) + 1
        right_candidates = [x for x in [text.find(".", m.end()), text.find("!", m.end()), text.find("?", m.end()), text.find("\n", m.end())] if x >= 0]
        right = min(right_candidates) + 1 if right_candidates else min(len(text), m.end()+220)
        context = re.sub(r"\s+", " ", text[left:right]).strip()
        page = 1
        for pos, p in pages:
            if pos <= m.start(): page = p
            else: break
        events.append({"date": d.strftime("%d/%m/%Y"), "event": context, "page": page})
    events.sort(key=lambda x: datetime.strptime(x["date"], "%d/%m/%Y"))
    return events

def estimate_hearing_duration(text):
    rules = {
        "Multiple disputed positions": ["denies", "disputes", "contested", "opposes"],
        "Multiple issues": ["issues for consideration", "whether", "questions before the court"],
        "Documentary material": ["evidence", "documents", "records", "report", "deed", "register"],
        "Witness / expert material": ["witness", "expert", "forensic", "medical report"],
        "Interim relief / procedural application": ["injunction", "stay order", "bail", "interim relief", "application"],
    }
    reasons = [label for label, words in rules.items() if any(w in text.lower() for w in words)]
    score = len(reasons)
    if score <= 1: band = "15–30 minutes"
    elif score <= 2: band = "30–60 minutes"
    elif score <= 4: band = "1–2 hours"
    else: band = "2+ hours"
    return {"complexity_score": score, "estimated_duration": band, "reasons": reasons,
            "note": "Illustrative planning band only; not calibrated against actual court hearing data."}

def assess_priority(text):
    rules = {
        "Time-sensitive relief or deadline mentioned": (["urgent", "immediate relief", "interim relief", "stay order", "deadline", "within days"], 3),
        "Pending document or evidence mentioned": (["pending", "not submitted", "not filed", "not yet provided", "missing document"], 2),
        "Adjournment history mentioned": (["adjourned", "adjournment", "adjournments"], 1),
        "Ongoing harm or safety concern mentioned": (["threatened", "continuing harm", "immediate danger", "risk to safety", "ongoing interference"], 3),
    }
    score, reasons = 0, []
    for label, (terms, weight) in rules.items():
        if any(t in text.lower() for t in terms):
            score += weight; reasons.append(label)
    level = "High attention" if score >= 6 else "Moderate attention" if score >= 3 else "Routine attention"
    return {"score": score, "level": level, "reasons": reasons,
            "note": "Administrative preparation indicator; not judicial priority or a legal conclusion."}

def assess_impact(text):
    t = text.lower()
    dimensions = {
        "Human impact": ["injury", "death", "health", "medical", "child", "family", "displacement", "harassment", "safety"],
        "Financial impact": ["financial loss", "compensation", "damages", "loan", "debt", "salary", "wages", "property value", "refund"],
        "Public impact": ["public", "community", "environment", "pollution", "government", "public interest", "residents"],
        "Time sensitivity": ["urgent", "immediate", "deadline", "next hearing", "interim relief", "perishable", "limitation"],
        "Vulnerability impact": ["minor", "child", "elderly", "senior citizen", "disability", "victim", "dependent", "protected witness"],
    }
    out = {}
    for label, terms in dimensions.items():
        hits = [term for term in terms if re.search(r"(?<!\w)"+re.escape(term)+r"(?!\w)", t)]
        out[label] = {"indicators": hits, "level": "Indicator present" if hits else "Not identified in uploaded text"}
    return out

def readiness_check(text, category):
    t = text.lower()
    common = {
        "Case number or reference": ["case number", "case no", "petition no", "cc no", "os no"],
        "Parties identified": ["petitioner", "plaintiff", "defendant", "respondent", "complainant", "accused"],
        "Filing / procedural date": ["filing date", "filed on", "filed"],
        "Hearing information": ["hearing", "next date", "listed for"],
        "Evidence / document references": ["evidence", "document", "report", "record", "annexure"],
        "Current status or pending step": ["current status", "pending", "adjourned", "next hearing"],
    }
    domain = {
        "Criminal": {"Investigation / complaint reference": ["fir", "police complaint", "investigation report"],
                     "Witness / forensic / digital evidence reference": ["witness", "forensic", "cctv", "digital evidence"]},
        "Property": {"Title / ownership document reference": ["sale deed", "title deed", "ownership", "patta"],
                     "Property identification reference": ["survey number", "plot", "boundary", "land"]},
        "Family / Matrimonial": {"Marriage / relationship record reference": ["marriage certificate", "marriage"],
                                 "Maintenance / custody details": ["maintenance", "custody", "dependent"]},
        "Labour / Employment": {"Employment record reference": ["employment contract", "appointment letter", "employee"],
                                "Wage / termination record reference": ["salary", "wages", "termination"]},
        "Consumer": {"Purchase / service record reference": ["invoice", "receipt", "service provider", "warranty"]},
    }
    checks = []
    for label, terms in {**common, **domain.get(category, {})}.items():
        found = any(term in t for term in terms)
        checks.append({"item": label, "status": "Mentioned in uploaded text" if found else "Not found in uploaded text"})
    completed = sum(x["status"].startswith("Mentioned") for x in checks)
    score = round(completed / len(checks) * 100) if checks else 0
    return {"score": score, "checks": checks,
            "note": "Document-presence indicator only. Absence from this upload does not prove absence from the complete case file."}

def adjournment_risk(text):
    t = text.lower()
    factors = []
    if any(x in t for x in ["adjourned", "adjournment", "adjournments"]): factors.append("Prior adjournment is mentioned")
    if any(x in t for x in ["pending", "not submitted", "not yet provided", "not filed"]): factors.append("Pending material is mentioned")
    if any(x in t for x in ["witness unavailable", "witness absent", "not present"]): factors.append("Witness availability concern is mentioned")
    if any(x in t for x in ["schedule conflict", "overlapping hearing", "conflicting schedule"]): factors.append("Scheduling conflict is mentioned")
    level = "High indicator level" if len(factors) >= 3 else "Moderate indicator level" if len(factors) == 2 else "Low indicator level"
    return {"level": level, "factors": factors,
            "note": "Rule-based prototype indicator, not a validated prediction of adjournment."}

def extract_case_metadata(text):
    def find(pattern):
        m = re.search(pattern, text, re.I)
        return m.group(1).strip() if m else ""
    return {
        "case_number": find(r"(?:Case Number|Case No\.?|C\.C\. No\.?|O\.S\. No\.?)\s*[:\-]?\s*([A-Z0-9./ -]+)"),
        "court": find(r"(IN THE COURT OF[^\n]+)"),
        "filing_date": find(r"Filing Date\s*[:\-]\s*([0-9./-]+)"),
    }
