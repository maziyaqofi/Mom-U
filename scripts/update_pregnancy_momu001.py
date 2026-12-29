import json
from pathlib import Path

CORPUS_PATH = Path("data/processed/pregnancy_corpus.jsonl")

TARGET_ID = "MOMU_001"

CONTENT = """12-Week Dating Scan

The NHS explains that pregnant women in England are usually offered
an ultrasound dating scan at around 10 to 14 weeks of pregnancy.

Purpose of the scan:
- Estimate how far along the pregnancy is.
- Calculate the estimated due date (EDD).
- Check the baby's development and growth location.
- Determine whether the pregnancy involves more than one baby.

Screening information:
The dating scan may be combined with screening for Down's syndrome
if the pregnant person has agreed to screening and the scan takes
place between 10 and 14 weeks.

The combined screening test involves a blood test and an ultrasound
measurement of the fluid at the back of the baby's neck
(nuchal translucency).

The NHS also describes alternative screening arrangements when
the dating scan takes place after 14 weeks.

Important:
This information describes NHS services in England.
Screening availability and schedules may differ in other countries.

Source: NHS
"""

with CORPUS_PATH.open("r", encoding="utf-8") as file:
    documents = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

target_found = False

for doc in documents:
    if doc.get("document_id") == TARGET_ID:
        doc["content"] = CONTENT
        doc["extraction_scope"] = "curated_source_summary"
        doc["extraction_status"] = "extracted"
        target_found = True
        break

if not target_found:
    raise ValueError(f"{TARGET_ID} was not found.")

with CORPUS_PATH.open("w", encoding="utf-8") as file:
    for doc in documents:
        file.write(json.dumps(doc, ensure_ascii=False) + "\n")

print(f"Updated {TARGET_ID} successfully.")
