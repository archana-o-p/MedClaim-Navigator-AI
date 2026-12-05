import json
import re
from pathlib import Path

import fitz

from langchain_core.messages import SystemMessage, HumanMessage

from langchain_ollama import ChatOllama

from config import OLLAMA_MODEL, OLLAMA_BASE_URL


# =========================================================
# COMPARISON CATEGORIES
# =========================================================

POLICY_CATEGORIES = [
    "Policy Name",
    "Sum Insured",
    "Initial Waiting Period",
    "Pre-existing Disease Waiting Period",
    "Specific Disease Waiting Period",
    "Room Rent Restrictions",
    "Co-payment",
    "Deductible",
    "Exclusions",
    "Restoration Benefits",
    "No Claim Bonus",
    "Important Conditions"
]


# =========================================================
# LLM INSTRUCTIONS
# =========================================================

SYSTEM_INSTRUCTIONS = """
You are a health insurance policy evidence extraction system.

Your task is to extract exact information from supplied
health insurance policy PDF pages.

You are NOT writing a comparison or making recommendations.

STRICT RULES:

1. Extract only information explicitly present in the pages.
2. Never invent policy conditions or amounts.
3. Never infer that a benefit is absent.
4. Do not treat missing information as an exclusion.
5. Do not confuse sum insured with a bonus or sub-limit.
6. Do not confuse co-payment with deductible.
7. Distinguish optional benefits from standard benefits.
8. Preserve conditions, age limits and policy variants.
9. Return exact quotations from the supplied pages.
10. Do not invent page numbers.

Return valid JSON only.

Use this exact structure:

{
    "evidence": [
        {
            "page": 1,
            "category": "Co-payment",
            "status": "found",
            "value": "5%",
            "conditions": "Applicable under the stated conditions",
            "evidence_text": "Exact quotation from the page"
        }
    ]
}

Allowed status values:

- found
- conditional
- explicitly_excluded

If a page does not contain relevant information,
return an empty evidence array.

Do not create evidence for information that is not present.
"""


# =========================================================
# HELPER: NORMALIZE TEXT FOR QUOTATION VERIFICATION
# =========================================================

def normalize_text(text):

    text = str(text).lower()

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# =========================================================
# HELPER: PARSE JSON FROM OLLAMA
# =========================================================

def parse_llm_json(response):

    content = str(response).strip()

    content = re.sub(
        r"<think>.*?</think>",
        "",
        content,
        flags=re.DOTALL
    ).strip()

    # Remove Markdown code fences if present.
    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(
        r"\s*```$",
        "",
        content
    )

    try:
        return json.loads(content)

    except json.JSONDecodeError:

        # Attempt to recover a JSON object.
        match = re.search(
            r"\{.*\}",
            content,
            flags=re.DOTALL
        )

        if not match:
            raise ValueError(
                "Ollama did not return valid JSON."
            )

        return json.loads(match.group(0))


# =========================================================
# HELPER: VERIFY EXACT QUOTATION
# =========================================================

def verify_evidence_quote(evidence_text, page_text):

    if not evidence_text or not page_text:
        return False

    quote = normalize_text(evidence_text)
    original = normalize_text(page_text)

    if len(quote) < 15:
        return False

    return quote in original


# =========================================================
# INITIALIZE LOCAL LLM
# =========================================================

def get_evidence_llm():

    return ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=0,
        num_predict=2048,
        reasoning=False
    )


# =========================================================
# EXTRACT EVIDENCE FROM ONE PAGE BATCH
# =========================================================

def extract_batch_evidence(
    llm,
    source_name,
    pages
):

    page_content = []

    valid_page_numbers = set()

    for page_number, page_text in pages:

        valid_page_numbers.add(page_number)

        page_content.append(
            f"""
DOCUMENT: {source_name}
PAGE NUMBER: {page_number}

PAGE CONTENT:

{page_text}
"""
        )

    combined_pages = "\n\n".join(page_content)

    human_prompt = f"""
Extract health insurance evidence from the following pages.

DOCUMENT:
{source_name}

AVAILABLE CATEGORIES:

{json.dumps(POLICY_CATEGORIES, indent=2)}

IMPORTANT:

- Extract all relevant clauses.
- Include the exact page number.
- Return the exact supporting quotation.
- Do not create evidence if a category is absent.
- A clause about an optional benefit must retain its
  optional status in the conditions.
- An exclusion must only be recorded when the wording
  explicitly indicates an exclusion.
- Return JSON only.

DOCUMENT PAGES:

{combined_pages}
"""

    response = llm.invoke([
        SystemMessage(content=SYSTEM_INSTRUCTIONS),
        HumanMessage(content=human_prompt)
    ])

    parsed = parse_llm_json(
        response.content
    )

    if not isinstance(parsed, dict):
        raise ValueError("Invalid extraction response.")

    evidence_items = parsed.get(
        "evidence",
        []
    )

    if not isinstance(evidence_items, list):
        raise ValueError("Evidence must be a list.")

    page_lookup = {
        page_number: page_text
        for page_number, page_text in pages
    }

    verified_evidence = []

    for item in evidence_items:

        if not isinstance(item, dict):
            continue

        category = item.get("category")

        if category not in POLICY_CATEGORIES:
            continue

        try:
            page_number = int(item.get("page"))
        except (ValueError, TypeError):
            continue

        if page_number not in valid_page_numbers:
            continue

        evidence_text = str(
            item.get("evidence_text", "")
        ).strip()

        original_page = page_lookup[page_number]

        # Reject quotations not found in the original page.
        if not verify_evidence_quote(
            evidence_text,
            original_page
        ):
            continue

        status = item.get("status", "found")

        if status not in [
            "found",
            "conditional",
            "explicitly_excluded"
        ]:
            status = "found"

        # Only accept an explicit exclusion when the quote
        # contains exclusion-related wording.
        if status == "explicitly_excluded":

            exclusion_pattern = (
                r"\bnot covered\b|"
                r"\bexcluded\b|"
                r"\bexclusion\b|"
                r"\bshall not be covered\b|"
                r"\bnot payable\b"
            )

            if not re.search(
                exclusion_pattern,
                evidence_text,
                flags=re.IGNORECASE
            ):
                status = "found"

        record = {
            "policy": source_name,
            "category": category,
            "status": status,
            "value": str(
                item.get("value", "")
            ).strip(),
            "conditions": str(
                item.get("conditions", "")
            ).strip(),
            "source": source_name,
            "page": page_number,
            "evidence_text": evidence_text
        }

        verified_evidence.append(record)

    return verified_evidence


# =========================================================
# EXTRACT EVIDENCE FROM A COMPLETE PDF
# =========================================================

def extract_policy_evidence(
    pdf_path,
    llm=None,
    batch_size=2
):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"Policy PDF not found: {pdf_path}"
        )

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(
            "Only PDF policy documents are supported."
        )

    if llm is None:
        llm = get_evidence_llm()

    all_evidence = []

    unreadable_pages = []
    extraction_errors = []

    try:

        with fitz.open(pdf_path) as pdf:

            total_pages = len(pdf)

            pages = []

            for page_index, page in enumerate(pdf):

                page_number = page_index + 1

                text = page.get_text("text").strip()

                if not text:

                    unreadable_pages.append(
                        page_number
                    )

                    continue

                pages.append(
                    (page_number, text)
                )

            # Process all readable pages, not only FAISS
            # top-ranked passages.
            for start in range(
                0,
                len(pages),
                batch_size
            ):

                batch = pages[
                    start:start + batch_size
                ]

                try:

                    batch_results = extract_batch_evidence(
                        llm=llm,
                        source_name=pdf_path.name,
                        pages=batch
                    )

                    all_evidence.extend(
                        batch_results
                    )

                except Exception as error:

                    extraction_errors.append({
                        "pages": [
                            page_number
                            for page_number, _ in batch
                        ],
                        "error": str(error)
                    })

            return {
                "policy": pdf_path.name,
                "total_pages": total_pages,
                "readable_pages": len(pages),
                "unreadable_pages": unreadable_pages,
                "evidence": all_evidence,
                "extraction_errors": extraction_errors
            }

    except Exception as error:

        raise RuntimeError(
            f"Could not extract policy evidence "
            f"from {pdf_path.name}: {error}"
        )


# =========================================================
# EXTRACT EVIDENCE FROM MULTIPLE POLICIES
# =========================================================

def extract_multiple_policy_evidence(
    pdf_paths,
    llm=None
):

    if llm is None:
        llm = get_evidence_llm()

    results = []

    for pdf_path in pdf_paths:

        result = extract_policy_evidence(
            pdf_path=pdf_path,
            llm=llm
        )

        results.append(result)

    return results