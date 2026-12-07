import re

TAXONOMY = {
    "Civil": ["civil suit", "plaintiff", "defendant", "declaration", "specific performance", "damages"],
    "Criminal": ["criminal", "accused", "prosecution", "fir", "charge sheet", "chargesheet", "theft", "robbery", "assault", "murder", "fraud", "bail"],
    "Property": ["property", "ownership", "sale deed", "title deed", "possession", "boundary", "encroachment", "partition"],
    "Family / Matrimonial": ["divorce", "matrimonial", "marriage", "maintenance", "alimony", "child custody", "domestic violence", "guardianship"],
    "Financial / Banking": ["loan", "debt", "recovery", "bank account", "cheque bounce", "negotiable instrument", "financial creditor"],
    "Consumer": ["consumer", "deficiency in service", "defective product", "unfair trade practice", "warranty", "refund"],
    "Labour / Employment": ["employee", "employer", "employment contract", "wrongful termination", "unpaid wages", "industrial dispute", "gratuity", "retrenchment"],
    "Constitutional / Public Law": ["writ petition", "fundamental rights", "article 14", "article 19", "article 21", "mandamus", "habeas corpus", "public interest litigation"],
    "Land / Revenue": ["land acquisition", "revenue records", "survey number", "patta", "mutation", "government land"],
    "Commercial / Contract": ["commercial dispute", "breach of contract", "agreement", "partnership", "shareholder", "arbitration", "contractual obligation"],
    "Cybercrime": ["cybercrime", "online fraud", "identity theft", "data breach", "hacking", "phishing", "unauthorized access", "digital evidence"],
    "Motor Accident / Insurance": ["motor accident", "road accident", "insurance claim", "third party claim", "vehicle damage", "motor vehicle"],
    "Environmental": ["environmental pollution", "air pollution", "water pollution", "illegal mining", "environmental clearance", "waste disposal"],
    "Intellectual Property": ["copyright", "trademark", "patent", "trade secret", "intellectual property", "passing off"],
    "Insolvency / Bankruptcy": ["insolvency", "bankruptcy", "liquidation", "operational creditor", "resolution professional", "debt restructuring"],
    "Tax": ["income tax", "gst", "goods and services tax", "tax assessment", "tax demand", "tax appeal"],
    "Service Matters": ["service rules", "departmental enquiry", "promotion", "pension", "government employee", "service benefits"],
}
def _count(text, phrase):
    return len(re.findall(r"(?<!\w)" + re.escape(phrase.lower()) + r"(?!\w)", text.lower()))

def classify_case(text):
    scores = {cat: sum(_count(text, k) for k in keys) for cat, keys in TAXONOMY.items()}
    positive = {k:v for k,v in scores.items() if v > 0}
    ranked = sorted(positive.items(), key=lambda x: x[1], reverse=True)
    if not ranked:
        return {"primary": "Needs manual review", "secondary": [], "scores": scores, "match_share": 0.0, "status": "Unclassified"}
    total = sum(scores.values())
    top = ranked[0][1]
    primary = ranked[0][0]
    secondary = [k for k,v in ranked[1:] if v >= max(1, top * 0.35)][:3]
    share = round(top / total * 100, 1) if total else 0
    status = "Review suggested" if share < 55 or len(secondary) else "Suggested classification"
    return {"primary": primary, "secondary": secondary, "scores": scores, "match_share": share, "status": status}
