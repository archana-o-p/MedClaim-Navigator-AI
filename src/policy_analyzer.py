
class PolicyAnalyzer:

    def __init__(self, rag_engine):
        self.rag = rag_engine

    
    def compare(self, policy_names=None):

        question = """
        Compare all uploaded health insurance policies.

        Analyse the following categories separately:

        1. Sum Insured
        2. Initial Waiting Period
        3. Pre-existing Disease Waiting Period
        4. Specific Disease Waiting Period
        5. Room Rent Restrictions
        6. Co-payment
        7. Deductibles
        8. Exclusions
        9. Restoration Benefits
        10. No Claim Bonus
        11. Important Policy Conditions

        IMPORTANT RULES:

        - Compare only information found in the retrieved extracts.
        - Mention the policy name and page number.
        - Do not invent policy benefits or limitations.
        - Do not interpret missing information as zero restrictions.
        - Clearly identify information that could not be found.
        - Distinguish conditional benefits from unconditional benefits.
        - Explain differences in simple English.

        Present the comparison category by category.
        """

        return self.rag.compare_policies(question)


    def _build_question(self, category, instructions):

        return f"""
You are analysing health insurance policy documents.

ANALYSIS CATEGORY: {category}

IMPORTANT RULES:

1. Analyse ONLY the selected category.
2. Do not mix unrelated policy topics into the answer.
3. Use only information in the retrieved policy extracts.
4. Never invent policy terms, durations, percentages or conditions.
5. Do not assume that missing information means coverage exists.
6. Do not describe a benefit as excluded unless the extract
   explicitly states that it is excluded.
7. For every finding, mention the policy document and page
   number shown in the supplied context.
8. Include an exact quotation from the supplied extract.
9. Do not create examples of diseases or treatments unless
   they appear in the supplied extract.
10. If information is unavailable, write:
    "Not found in the retrieved policy extracts."
11. Explain the wording in simple English.
12. Do not provide a claim approval prediction.

Use these headings in your answer:

## 1. Findings
List only the findings relevant to this category.

## 2. Policy Evidence
For every finding, provide:
- Policy document
- Page number
- Exact quotation

## 3. Simple Explanation
Explain what the quoted clause means in simple English.

## 4. Conditions and Exceptions
Mention any conditions, limitations or exceptions stated
in the retrieved extracts.

## 5. Missing Information
Mention what could not be established from the retrieved
extracts.

CATEGORY-SPECIFIC INSTRUCTIONS:
{instructions}
"""

    def analyze_waiting_periods(self):

        instructions = """
Identify only:

- Initial waiting period
- Pre-existing disease waiting period
- Specific disease waiting period
- Maternity waiting period, if mentioned
- Accident-related exceptions
- Waiting period reductions or waivers
- Conditions related to continuous coverage
- Waiting periods applicable to an increased sum insured

Do not combine pre-existing disease and specific disease
waiting periods unless the policy wording explicitly connects
them.

Do not assume that all diseases have the same waiting period.
"""

        question = self._build_question(
            "Waiting Period Analysis",
            instructions
        )

        return self.rag.analyze_policy(question)

    def analyze_exclusions(self):

        instructions = """
Identify only policy exclusions and restrictions.

Separate the findings into:

- General exclusions
- Permanent exclusions
- Specific treatment exclusions
- Disease or condition exclusions
- Non-medical expense exclusions
- Temporary exclusions, if explicitly mentioned

Do not label a waiting period as a permanent exclusion.

Do not say that a treatment is excluded unless the retrieved
policy wording supports that statement.
"""

        question = self._build_question(
            "Exclusions Analysis",
            instructions
        )

        return self.rag.analyze_policy(question)

    def analyze_copayment(self):

        instructions = """
Identify only:

- Mandatory co-payment
- Conditional co-payment
- Age-related co-payment
- Location or hospital-related co-payment
- Voluntary deductible
- Compulsory deductible
- Other patient payment-sharing conditions

Mention the exact percentage or amount only when stated
in the retrieved policy extracts.

Do not confuse co-payment with deductible.
"""

        question = self._build_question(
            "Co-payment and Deductibles Analysis",
            instructions
        )

        return self.rag.analyze_policy(question)

    def analyze_room_rent(self):

        instructions = """
Identify only:

- Room rent limits
- Room category eligibility
- ICU limits
- Room upgrade restrictions
- Proportionate deductions
- Conditions affecting hospital room expenses

Do not assume that room rent is unlimited just because
a limit was not found in the retrieved extracts.
"""

        question = self._build_question(
            "Room Rent and ICU Analysis",
            instructions
        )

        return self.rag.analyze_policy(question)

    def analyze_benefits(self):

        instructions = """
Identify only benefits explicitly described in the policy.

Check for:

- Restoration or recharge of sum insured
- No-claim bonus
- Cumulative bonus
- Sum insured enhancement
- Preventive health check-ups
- Daycare treatment benefits
- Other additional benefits

For each benefit, identify its conditions, limits,
frequency and restrictions when stated.

Do not describe a conditional benefit as unconditional.
"""

        question = self._build_question(
            "Policy Benefits Analysis",
            instructions
        )

        return self.rag.analyze_policy(question)

    def analyze_conditions(self):

        instructions = """
Identify only important policy conditions, including:

- Policy renewal
- Grace period
- Portability
- Migration
- Continuity benefits
- Sum insured enhancement
- Claim notification requirements
- Policy cancellation
- Disclosure and declaration requirements

Explain the conditions without inventing consequences
that are not stated in the retrieved extracts.
"""

        question = self._build_question(
            "Important Policy Conditions Analysis",
            instructions
        )

        return self.rag.analyze_policy(question)

    def custom_analysis(self, question):

        if not question or not question.strip():
            raise ValueError("Please enter an analysis question.")

        instructions = """
Answer only the user's specific policy question.

Use exact quotations and source page numbers wherever
available. Clearly identify missing information.
Do not make assumptions about policy coverage.
"""

        formatted_question = self._build_question(
            "Custom Policy Analysis",
            instructions
        )

        formatted_question += f"""

USER QUESTION:
{question}
"""

        return self.rag.analyze_policy(formatted_question)

    def analyze(self, analysis_type, custom_question=None):

        analysis_functions = {
            "Waiting Period Analysis": self.analyze_waiting_periods,
            "Exclusions Analysis": self.analyze_exclusions,
            "Co-payment & Deductibles": self.analyze_copayment,
            "Room Rent & ICU Limits": self.analyze_room_rent,
            "Policy Benefits": self.analyze_benefits,
            "Important Conditions": self.analyze_conditions
        }

        if analysis_type == "Custom Policy Analysis":
            return self.custom_analysis(custom_question)

        function = analysis_functions.get(analysis_type)

        if function is None:
            raise ValueError("Invalid analysis category selected.")

        return function()
