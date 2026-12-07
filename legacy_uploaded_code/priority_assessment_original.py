
import re


def count_matches(text, keywords):
    """Count how many distinct keywords are present in the text."""

    text = text.lower()
    count = 0

    for keyword in keywords:
        pattern = r"\b" + re.escape(keyword.lower()) + r"\b"

        if re.search(pattern, text):
            count += 1

    return count


def assess_preparation_priority(text):

    text = text.lower()

    score = 0
    reasons = []

    # 1. Urgent relief indicators
    urgent_keywords = [
        "urgent",
        "immediate relief",
        "temporary injunction",
        "permanent injunction",
        "stay order",
        "anticipatory bail",
        "interim bail",
        "interim relief",
        "urgent hearing"
    ]

    if count_matches(text, urgent_keywords) > 0:
        score += 3
        reasons.append(
            "Urgent or interim relief indicators are mentioned."
        )

    # 2. Pending documents or evidence
    pending_keywords = [
        "pending",
        "not submitted",
        "not filed",
        "yet to be filed",
        "original documents",
        "missing documents",
        "cctv footage",
        "forensic report",
        "medical report",
        "witness statement"
    ]

    if count_matches(text, pending_keywords) > 0:
        score += 2
        reasons.append(
            "Pending documents or evidence require review."
        )

    # 3. Previous adjournments
    adjournment_keywords = [
        "adjourned",
        "adjournment",
        "adjournments"
    ]

    if count_matches(text, adjournment_keywords) > 0:
        score += 1
        reasons.append(
            "Previous adjournment activity is recorded."
        )

    # 4. Ongoing dispute or alleged activity
    dispute_keywords = [
        "interfered",
        "interference",
        "disputed property",
        "disputed land",
        "threatened",
        "ongoing dispute",
        "continuing violation",
        "repeated offence"
    ]

    if count_matches(text, dispute_keywords) > 0:
        score += 2
        reasons.append(
            "Ongoing dispute or alleged violation indicators are mentioned."
        )

    # Preparation attention level
    if score >= 6:
        level = "High"
    elif score >= 3:
        level = "Moderate"
    else:
        level = "Low"

    return {
        "score": score,
        "level": level,
        "reasons": reasons
    }


def assess_case_impact(text):

    text = text.lower()

    impact_indicators = {

        # 1. Civil and property cases
        "Property / Possession": [
            "property",
            "possession",
            "land",
            "plot",
            "boundary",
            "ownership",
            "title deed",
            "sale deed",
            "encroachment",
            "partition",
            "eviction"
        ],

        # 2. Financial disputes
        "Financial / Monetary": [
            "financial loss",
            "compensation",
            "damages",
            "monetary",
            "loan",
            "debt",
            "recovery",
            "outstanding amount",
            "payment default",
            "refund",
            "bank account"
        ],

        # 3. Criminal cases
        "Criminal / Investigation": [
            "criminal",
            "crime",
            "accused",
            "complainant",
            "prosecution",
            "police complaint",
            "police investigation",
            "fir",
            "charge sheet",
            "chargesheet",
            "theft",
            "robbery",
            "fraud",
            "assault",
            "murder",
            "criminal breach of trust",
            "evidence collection",
            "forensic report",
            "cctv footage",
            "witness statement",
            "arrest",
            "bail"
        ],

        # 4. Family law cases
        "Family / Matrimonial": [
            "divorce",
            "matrimonial",
            "marriage",
            "maintenance",
            "alimony",
            "child custody",
            "custody",
            "domestic violence",
            "dowry",
            "marital dispute",
            "guardianship",
            "family court",
            "judicial separation"
        ],

        # 5. Labour and employment disputes
        "Labour / Employment": [
            "employment",
            "employee",
            "employer",
            "workplace",
            "termination",
            "wrongful dismissal",
            "unpaid wages",
            "salary",
            "industrial dispute",
            "labour dispute",
            "provident fund",
            "gratuity",
            "retrenchment",
            "workplace harassment"
        ],

        # 6. Consumer disputes
        "Consumer Protection": [
            "consumer",
            "deficiency in service",
            "defective product",
            "product defect",
            "unfair trade practice",
            "consumer complaint",
            "warranty",
            "refund",
            "manufacturer",
            "service provider"
        ],

        # 7. Commercial and contract disputes
        "Commercial / Contractual": [
            "commercial dispute",
            "breach of contract",
            "contractual obligation",
            "agreement",
            "business dispute",
            "partnership",
            "shareholder",
            "arbitration",
            "business transaction",
            "non-payment",
            "specific performance"
        ],

        # 8. Land and revenue disputes
        "Land / Revenue": [
            "revenue records",
            "land acquisition",
            "survey number",
            "mutation",
            "patta",
            "chitta",
            "adangal",
            "land registration",
            "government land",
            "land survey",
            "revenue department"
        ],

        # 9. Motor accident and insurance cases
        "Motor Accident / Insurance": [
            "motor accident",
            "road accident",
            "vehicle accident",
            "motor vehicle",
            "insurance claim",
            "insurance policy",
            "third party claim",
            "vehicle damage",
            "accident compensation",
            "driving licence"
        ],

        # 10. Cybercrime and digital offences
        "Cybercrime / Digital": [
            "cybercrime",
            "cyber fraud",
            "online fraud",
            "identity theft",
            "data breach",
            "hacking",
            "phishing",
            "unauthorized access",
            "digital evidence",
            "electronic evidence",
            "social media",
            "online transaction"
        ],

        # 11. Constitutional and public law
        "Constitutional / Public Law": [
            "fundamental rights",
            "constitutional rights",
            "writ petition",
            "article 14",
            "article 19",
            "article 21",
            "habeas corpus",
            "mandamus",
            "certiorari",
            "government authority",
            "public interest litigation",
            "administrative action"
        ],

        # 12. Environmental disputes
        "Environmental": [
            "environmental pollution",
            "air pollution",
            "water pollution",
            "noise pollution",
            "environmental damage",
            "illegal mining",
            "forest conservation",
            "environmental clearance",
            "waste disposal"
        ],

        # 13. Intellectual property disputes
        "Intellectual Property": [
            "copyright",
            "trademark",
            "patent",
            "intellectual property",
            "trade secret",
            "infringement",
            "brand infringement",
            "passing off"
        ],

        # 14. Insolvency and bankruptcy
        "Insolvency / Bankruptcy": [
            "insolvency",
            "bankruptcy",
            "corporate insolvency",
            "liquidation",
            "creditor",
            "financial creditor",
            "operational creditor",
            "resolution professional",
            "debt restructuring"
        ],

        # 15. Procedural matters
        "Procedural / Court Proceedings": [
            "adjournment",
            "adjournments",
            "adjourned",
            "written statement",
            "pending documents",
            "hearing",
            "evidence",
            "cross examination",
            "cross-examination",
            "affidavit",
            "summons",
            "notice",
            "court order",
            "appeal",
            "petition"
        ],

        # 16. Requested legal relief
        "Requested Legal Relief": [
            "injunction",
            "stay order",
            "permanent injunction",
            "temporary injunction",
            "compensation",
            "damages",
            "reinstatement",
            "maintenance",
            "bail",
            "quashing",
            "specific performance",
            "restitution"
        ]
    }

    identified_impacts = {}

    for category, keywords in impact_indicators.items():

        matches = [
            keyword
            for keyword in keywords
            if re.search(
                r"\b" + re.escape(keyword) + r"\b",
                text
            )
        ]

        if matches:
            identified_impacts[category] = matches

    return identified_impacts
