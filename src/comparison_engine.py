
from src.policy_evidence import (
    POLICY_CATEGORIES,
    extract_multiple_policy_evidence
)


# =========================================================
# STATUS LABELS
# =========================================================

STATUS_LABELS = {
    "found": "Found in policy",
    "conditional": "Conditional benefit or provision",
    "explicitly_excluded": "Explicitly excluded"
}


# =========================================================
# GROUP EVIDENCE BY POLICY AND CATEGORY
# =========================================================

def group_policy_evidence(policy_results):

    grouped = {}

    for policy_result in policy_results:

        policy_name = policy_result["policy"]

        grouped[policy_name] = {}

        for category in POLICY_CATEGORIES:

            grouped[policy_name][category] = []

        for item in policy_result["evidence"]:

            category = item["category"]

            if category in grouped[policy_name]:

                grouped[policy_name][category].append(
                    item
                )

    return grouped


# =========================================================
# FORMAT ONE POLICY'S EVIDENCE
# =========================================================

def format_category_evidence(items):

    if not items:

        return (
            "**Not found in extracted evidence.** "
            "This does not establish that the benefit "
            "or condition is absent."
        )

    formatted = []

    for item in items:

        status = STATUS_LABELS.get(
            item["status"],
            "Found in policy"
        )

        value = item.get(
            "value",
            ""
        )

        conditions = item.get(
            "conditions",
            ""
        )

        page = item.get(
            "page",
            "Unknown"
        )

        source = item.get(
            "source",
            "Unknown"
        )

        evidence_text = item.get(
            "evidence_text",
            ""
        )

        entry = f"""
**{status}**

**Value:** {value if value else "Not separately identified"}

**Conditions:** {conditions if conditions else "Not separately identified"}

**Evidence:** "{evidence_text}"

**Source:** {source}, Page {page}
"""

        formatted.append(entry)

    return "\n\n".join(formatted)


# =========================================================
# BUILD COMPARISON TABLE
# =========================================================

def build_comparison_table(
    policy_names,
    grouped_evidence
):

    headers = [
        "Category"
    ] + policy_names

    lines = []

    lines.append(
        "| " + " | ".join(headers) + " |"
    )

    lines.append(
        "|" + "|".join(
            ["---"] * len(headers)
        ) + "|"
    )

    for category in POLICY_CATEGORIES:

        row = [category]

        for policy_name in policy_names:

            items = grouped_evidence.get(
                policy_name,
                {}
            ).get(
                category,
                []
            )

            if not items:

                cell = "Not found in extracted evidence"

            else:

                descriptions = []

                for item in items:

                    status = STATUS_LABELS.get(
                        item["status"],
                        "Found"
                    )

                    value = item.get(
                        "value",
                        ""
                    )

                    description = status

                    if value:
                        description += ": " + value

                    descriptions.append(
                        description
                    )

                cell = "; ".join(
                    descriptions
                )

            # Escape Markdown table separators.
            cell = cell.replace("|", "\\|")

            row.append(cell)

        lines.append(
            "| " + " | ".join(row) + " |"
        )

    return "\n".join(lines)


# =========================================================
# BUILD DETAILED EVIDENCE REPORT
# =========================================================

def build_evidence_report(
    policy_names,
    grouped_evidence,
    policy_results
):

    report = []

    report.append(
        "# Evidence-Based Insurance Policy Comparison"
    )

    report.append(
        "This report is generated from extracted clauses "
        "in the uploaded policy PDFs."
    )

    report.append(
        "\n## 1. Policy Comparison"
    )

    report.append(
        build_comparison_table(
            policy_names,
            grouped_evidence
        )
    )

    report.append(
        "\n## 2. Detailed Evidence"
    )

    for category in POLICY_CATEGORIES:

        report.append(
            f"\n### {category}"
        )

        for policy_name in policy_names:

            items = grouped_evidence.get(
                policy_name,
                {}
            ).get(
                category,
                []
            )

            report.append(
                f"\n**{policy_name}**"
            )

            report.append(
                format_category_evidence(items)
            )

    report.append(
        "\n## 3. PDF Processing Status"
    )

    for result in policy_results:

        report.append(
            f"""
### {result["policy"]}

- Total PDF pages: {result["total_pages"]}
- Readable pages: {result["readable_pages"]}
- Unreadable pages: {len(result["unreadable_pages"])}
- Verified evidence records: {len(result["evidence"])}
- Extraction errors: {len(result["extraction_errors"])}
"""
        )

        if result["unreadable_pages"]:

            report.append(
                "Unreadable pages: "
                + ", ".join(
                    map(
                        str,
                        result["unreadable_pages"]
                    )
                )
            )

        if result["extraction_errors"]:

            report.append(
                "\nSome page batches could not be processed. "
                "The report is incomplete and requires another run."
            )

    report.append(
        "\n## 4. Important Interpretation Rules"
    )

    report.append(
        """
- Not found does not mean not covered.
- Explicitly excluded means an exclusion clause was extracted.
- Conditional provisions must be read with their conditions.
- Optional benefits may not be selected by the policyholder.
- Individual coverage must be verified using the policy schedule.
- This report does not determine claim approval.
"""
    )

    report.append(
        "\n## 5. Disclaimer"
    )

    report.append(
        "This report is an informational interpretation of "
        "extracted policy wording. Verify all terms, selected "
        "benefits and endorsements with the insurance provider."
    )

    return "\n".join(report)


# =========================================================
# MAIN COMPARISON FUNCTION
# =========================================================

def compare_policy_documents(pdf_paths, llm=None):

    if len(pdf_paths) < 2:

        return {
            "answer": (
                "At least two policy PDFs are required."
            ),
            "policy_results": [],
            "sources": [],
            "complete": False
        }

    # Extract evidence directly from original PDFs.
    policy_results = extract_multiple_policy_evidence(
        pdf_paths=pdf_paths,
        llm=llm
    )

    policy_names = [
        result["policy"]
        for result in policy_results
    ]

    grouped_evidence = group_policy_evidence(
        policy_results
    )

    report = build_evidence_report(
        policy_names=policy_names,
        grouped_evidence=grouped_evidence,
        policy_results=policy_results
    )

    # Build source list from verified evidence.
    sources = []

    seen = set()

    for result in policy_results:

        for item in result["evidence"]:

            key = (
                item["source"],
                item["page"]
            )

            if key not in seen:

                seen.add(key)

                sources.append({
                    "document": item["source"],
                    "page": item["page"]
                })

    # Mark report incomplete if any page batch failed
    # or any page could not be read.
    complete = all(
        not result["extraction_errors"]
        and not result["unreadable_pages"]
        for result in policy_results
    )

    return {
        "answer": report,
        "policy_results": policy_results,
        "sources": sources,
        "confidence": {
            "level": (
                "Complete extraction run"
                if complete
                else "Incomplete extraction run"
            ),
            "score": None,
            "description": (
                "Extraction and quotation validation completed."
                if complete
                else "Some pages could not be processed. "
                     "Do not treat this comparison as complete."
            ),
            "metric": "Document processing status, not factual confidence"
        },
        "complete": complete
    }
