
from extract_text import extract_document
from summarizer import textrank_summarizer
from case_classifier import classify_case
from text_preprocessing import clean_text, split_sentences
from priority_assessment import (
    assess_preparation_priority,
    assess_case_impact
)
from date_analysis import (
    extract_important_dates,
    estimate_hearing_duration
)


# Step 1: Extract PDF text
file_path = "sample_documents/sample_criminal_case_test.pdf"

raw_text = extract_document(file_path)


# Step 2: Clean extracted text
cleaned_text = clean_text(raw_text)


# Step 3: Split into sentences
sentences = split_sentences(cleaned_text)


# Step 4: Display results
print("\n========== CLEANED LEGAL TEXT ==========\n")

print(cleaned_text)

print("\n========== PREPROCESSING STATISTICS ==========")

print("Raw characters:", len(raw_text))
print("Cleaned characters:", len(cleaned_text))
print("Total words:", len(cleaned_text.split()))
print("Total sentences:", len(sentences))


print("\n========== FIRST 5 SENTENCES ==========\n")

for number, sentence in enumerate(sentences[:5], start=1):
    print(f"{number}. {sentence}")
# Step 5: Generate legal document summary

summary = textrank_summarizer(
    sentences,
    summary_ratio=0.30
)

print("\n========== TEXTRANK SUMMARY ==========\n")

for sentence in summary:
    print(sentence)

print("\nSummary sentences:", len(summary))
print("Original sentences:", len(sentences))

# Case Classification

classification = classify_case(cleaned_text)

print("\n========== CASE CLASSIFICATION ==========")

print("Predicted Category:", classification["category"])

print("Keyword Match Score:", classification["confidence"], "%")

print("\nCategory Scores:")

for category, score in classification["scores"].items():
    print(category, ":", score)



# Preparation Priority Assessment

priority = assess_preparation_priority(cleaned_text)

print("\n========== PREPARATION PRIORITY ==========")

print("Preparation Attention:", priority["level"])
print("Priority Score:", priority["score"])

print("\nReasons:")

for reason in priority["reasons"]:
    print("-", reason)


# Case Impact Assessment

impact = assess_case_impact(cleaned_text)

print("\n========== CASE IMPACT ASSESSMENT ==========")

if impact:

    for category, indicators in impact.items():

        print("\nImpact Area:", category)
        print("Identified Indicators:", ", ".join(indicators))

else:
    print("No impact indicators identified.")

# Important Date Extraction

important_dates = extract_important_dates(cleaned_text)

print("\n========== IMPORTANT CASE DATES ==========")

for item in important_dates:

    print("\nDate:", item["date"])
    print("Context:", item["context"])


# Hearing Duration Estimation

hearing = estimate_hearing_duration(cleaned_text)

print("\n========== HEARING DURATION ESTIMATE ==========")

print("Complexity:", hearing["complexity_level"])

print("Complexity Score:", hearing["complexity_score"])

print("Estimated Duration:", hearing["estimated_duration"])

print("\nReasons:")

for reason in hearing["reasons"]:
    print("-", reason)
