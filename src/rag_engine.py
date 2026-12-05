
import re
import time

from langchain_ollama import ChatOllama
from langchain_core.output_parsers import StrOutputParser

from config import (
    OLLAMA_MODEL,
    OLLAMA_BASE_URL,
    TOP_K
)

from src.prompts import (
    RAG_PROMPT,
    COMPARISON_PROMPT,
    CLAIM_PROMPT,
    ANALYSIS_PROMPT
)


COMPARISON_TOP_K = 2

BROAD_QUESTION_MAX_RESULTS = 16
BROAD_QUESTION_TOP_K = 2


COMPARISON_CATEGORIES = {

    "Policy Name": (
        "official policy name product name insurer policy title "
        "policy wording product variant"
    ),

    "Sum Insured": (
        "sum insured basic sum insured maximum coverage amount "
        "individual family floater coverage limit"
    ),

    "Initial Waiting Period": (
        "initial waiting period illness accident first 30 days "
        "policy commencement date"
    ),

    "Pre-existing Disease Waiting Period": (
        "pre-existing disease PED waiting period declared diseases "
        "continuous coverage years waiting period"
    ),

    "Specific Disease Waiting Period": (
        "specific waiting period named diseases surgeries "
        "specified illnesses waiting period months years"
    ),

    "Room Rent Restrictions": (
        "room rent room category room eligibility hospital room "
        "boarding expenses proportionate deduction room rent limit"
    ),

    "Co-payment": (
        "co-payment copayment co-pay percentage policyholder "
        "share of admissible claim amount conditions"
    ),

    "Deductible": (
        "deductible compulsory deductible voluntary deductible "
        "amount payable before insurer coverage conditions"
    ),

    "Exclusions": (
        "permanent exclusions general exclusions specific exclusions "
        "expenses not covered illnesses not covered"
    ),

    "Restoration Benefits": (
        "restoration of sum insured recharge benefit reinstatement "
        "automatic restoration exhausted sum insured conditions"
    ),

    "No Claim Bonus": (
        "no claim bonus cumulative bonus renewal bonus "
        "increase in sum insured claim free year"
    ),

    "Important Conditions": (
        "grace period policy renewal policy lapse portability "
        "continuity cancellation claim notification conditions"
    )
}


BROAD_POLICY_SEARCHES = [

    "policy overview introduction scope of policy eligibility "
    "insured persons policy period and general conditions",

    "health insurance coverage benefits hospitalisation "
    "inpatient treatment covered medical expenses",

    "pre hospitalisation post hospitalisation daycare treatment "
    "ambulance expenses and other policy benefits",

    "initial waiting period pre existing disease waiting period "
    "specific disease waiting periods",

    "room rent ICU limits co payment deductible sub limits "
    "financial restrictions and coverage limits",

    "general exclusions permanent exclusions specific exclusions "
    "expenses and treatments not covered",

    "claim procedure cashless hospitalisation reimbursement "
    "claim documents notification and submission requirements",

    "restoration benefit recharge benefit cumulative bonus "
    "no claim bonus and optional add on covers",

    "policy renewal grace period portability migration "
    "cancellation and policy continuity"
]


class MedClaimRAG:

    def __init__(self, vector_store):

        self.vector_store = vector_store

        # Existing LLM configuration.
        # Kept unchanged for the other three modules.
        self.llm = ChatOllama(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=0.1,
            num_predict=4096,
            reasoning=True
        )

        # Separate LLM configuration ONLY for Claim Assistance.
        # This prevents lengthy reasoning from consuming the
        # entire output-token limit before the final answer.
        self.claim_llm = ChatOllama(
            model=OLLAMA_MODEL,
            base_url=OLLAMA_BASE_URL,
            temperature=0.1,
            num_predict=2048,
            reasoning=False
        )

        self.output_parser = StrOutputParser()

    # ---------------------------------------------------------
    # 1. RETRIEVE DOCUMENTS
    # ---------------------------------------------------------

    def retrieve_documents(self, question, k=None, source=None):

        if k is None:
            k = TOP_K

        search_kwargs = {}

        if source:
            search_kwargs["filter"] = {
                "source": source
            }

        results = self.vector_store.similarity_search_with_score(
            question,
            k=k,
            **search_kwargs
        )

        return results

    # ---------------------------------------------------------
    # 2. DETECT BROAD POLICY QUESTIONS
    # ---------------------------------------------------------

    def is_broad_policy_question(self, question):

        question_lower = question.lower()

        broad_phrases = [

            "explain this policy",
            "explain the policy",
            "explain entire policy",
            "explain the entire policy",
            "explain whole policy",
            "explain this entire policy",
            "tell me about this policy",
            "tell me about the policy",
            "give me an overview",
            "policy overview",
            "summarize this policy",
            "summarise this policy",
            "summary of this policy",
            "what does this policy cover",
            "what all does this policy cover",
            "everything about this policy",
            "complete policy explanation",
            "full policy explanation"
        ]

        return any(
            phrase in question_lower
            for phrase in broad_phrases
        )

    # ---------------------------------------------------------
    # 3. REMOVE DUPLICATE DOCUMENT PASSAGES
    # ---------------------------------------------------------

    def deduplicate_results(self, results):

        unique_results = {}

        for document, score in results:

            source = document.metadata.get(
                "source",
                "Unknown"
            )

            page = document.metadata.get(
                "page",
                "Unknown"
            )

            content = document.page_content.strip()

            key = (
                source,
                page,
                content
            )

            if key not in unique_results:

                unique_results[key] = (
                    document,
                    score
                )

            elif float(score) < float(unique_results[key][1]):

                unique_results[key] = (
                    document,
                    score
                )

        return list(unique_results.values())

    # ---------------------------------------------------------
    # 4. RETRIEVE EVIDENCE FOR BROAD POLICY QUESTIONS
    # ---------------------------------------------------------

    def retrieve_broad_policy_evidence(
        self,
        question,
        source=None
    ):

        print(
            "\n[BROAD RAG] Retrieving policy overview evidence...",
            flush=True
        )

        all_results = []

        initial_results = self.retrieve_documents(
            question=question,
            k=BROAD_QUESTION_TOP_K,
            source=source
        )

        all_results.extend(initial_results)

        for search_query in BROAD_POLICY_SEARCHES:

            results = self.retrieve_documents(
                question=search_query,
                k=BROAD_QUESTION_TOP_K,
                source=source
            )

            all_results.extend(results)

        unique_results = self.deduplicate_results(
            all_results
        )

        unique_results.sort(
            key=lambda item: float(item[1])
        )

        selected_results = unique_results[
            :BROAD_QUESTION_MAX_RESULTS
        ]

        print(
            f"[BROAD RAG] Retrieved {len(selected_results)} "
            f"unique passages from {len(all_results)} search results.",
            flush=True
        )

        return selected_results

    # ---------------------------------------------------------
    # 5. RETRIEVAL RELEVANCE INDICATOR
    # ---------------------------------------------------------

    def calculate_confidence(self, results):

        """
        Retrieval relevance heuristic only.

        It is NOT factual confidence, claim approval probability,
        or policy coverage probability.
        """

        if not results:

            return {
                "level": "Low",
                "score": 0,
                "description": (
                    "No relevant policy passages were retrieved."
                ),
                "metric": "Retrieval relevance heuristic"
            }

        best_distance = min(
            float(score)
            for _, score in results
        )

        if best_distance <= 0.80:

            level = "High"
            score = 90

            description = (
                "The retrieved passages have strong similarity "
                "to the search query."
            )

        elif best_distance <= 1.30:

            level = "Moderate"
            score = 65

            description = (
                "The retrieved passages have moderate similarity "
                "to the search query."
            )

        else:

            level = "Low"
            score = 30

            description = (
                "The retrieved passages may not contain enough "
                "relevant information."
            )

        return {
            "level": level,
            "score": score,
            "description": description,
            "distance": round(best_distance, 4),
            "metric": "Retrieval relevance heuristic"
        }

    # ---------------------------------------------------------
    # 6. FORMAT RETRIEVED CONTEXT
    # ---------------------------------------------------------

    def format_context(self, results):

        context_parts = []

        for document, score in results:

            source = document.metadata.get(
                "source",
                "Unknown document"
            )

            page = document.metadata.get(
                "page",
                "Unknown"
            )

            content = f"""
SOURCE: {source}
PAGE: {page}

POLICY EXTRACT:
{document.page_content}
"""

            context_parts.append(content)

        return "\n\n".join(context_parts)

    # ---------------------------------------------------------
    # 7. EXTRACT UNIQUE SOURCES
    # ---------------------------------------------------------

    def extract_sources(self, results):

        sources = []
        seen = set()

        for document, score in results:

            source = document.metadata.get(
                "source",
                "Unknown"
            )

            page = document.metadata.get(
                "page",
                "Unknown"
            )

            key = (source, page)

            if key not in seen:

                seen.add(key)

                sources.append({
                    "document": source,
                    "page": page,
                    "distance": round(float(score), 4)
                })

        return sources

    # ---------------------------------------------------------
    # 8. GENERATE LLM RESPONSE
    # ---------------------------------------------------------

    def generate_llm_answer(
        self,
        prompt_template,
        context,
        question,
        label="RAG"
    ):

        print(
            f"\n[{label}] Building LLM chain...",
            flush=True
        )

        chain = prompt_template | self.llm

        print(
            f"[{label}] Sending request to Ollama...",
            flush=True
        )

        llm_start = time.time()

        message = chain.invoke({
            "context": context,
            "question": question
        })

        llm_time = time.time() - llm_start

        print(
            f"[{label}] Ollama completed in "
            f"{llm_time:.2f} seconds",
            flush=True
        )

        raw_content = getattr(
            message,
            "content",
            None
        )

        print(
            f"\n[{label}] RAW MODEL RESPONSE:",
            repr(raw_content),
            flush=True
        )

        metadata = getattr(
            message,
            "response_metadata",
            {}
        )

        print(
            f"\n[{label}] RESPONSE METADATA:",
            metadata,
            flush=True
        )

        additional_kwargs = getattr(
            message,
            "additional_kwargs",
            {}
        )

        print(
            f"\n[{label}] ADDITIONAL KWARGS:",
            additional_kwargs,
            flush=True
        )

        answer = self.output_parser.invoke(message)

        if isinstance(answer, str):

            answer = re.sub(
                r"<think>.*?</think>",
                "",
                answer,
                flags=re.DOTALL
            ).strip()

            for marker in (
                "Proposed answer:",
                "FINAL ANSWER:",
                "ANSWER:"
            ):

                if marker in answer:

                    idx = answer.rfind(marker)

                    answer = answer[
                        idx + len(marker):
                    ].strip()

                    break

        print(
            f"\n[{label}] PARSED ANSWER:",
            repr(answer),
            flush=True
        )

        if not isinstance(answer, str) or not answer.strip():

            print(
                f"\n[{label}] WARNING: MODEL RETURNED AN EMPTY ANSWER.",
                flush=True
            )

            answer = ""

        else:

            print(
                f"\n[{label}] Model generated "
                f"{len(answer)} characters.",
                flush=True
            )

        return answer, llm_time

    # ---------------------------------------------------------
    # 9. GENERATE CLAIM-SPECIFIC LLM RESPONSE
    # ---------------------------------------------------------

    def generate_claim_llm_answer(
        self,
        context,
        question
    ):

        """
        Uses the separate Claim Assistance LLM configuration.

        The other three modules continue using self.llm.
        """

        print(
            "\n[CLAIM ASSISTANCE] Building separate LLM chain...",
            flush=True
        )

        chain = CLAIM_PROMPT | self.claim_llm

        print(
            "[CLAIM ASSISTANCE] Sending request to Ollama...",
            flush=True
        )

        start_time = time.time()

        message = chain.invoke({
            "context": context,
            "question": question
        })

        llm_time = time.time() - start_time

        raw_content = getattr(
            message,
            "content",
            None
        )

        metadata = getattr(
            message,
            "response_metadata",
            {}
        )

        print(
            "[CLAIM ASSISTANCE] Ollama completed in "
            f"{llm_time:.2f} seconds",
            flush=True
        )

        print(
            "[CLAIM ASSISTANCE] RAW MODEL RESPONSE:",
            repr(raw_content),
            flush=True
        )

        print(
            "[CLAIM ASSISTANCE] RESPONSE METADATA:",
            metadata,
            flush=True
        )

        print(
            "[CLAIM ASSISTANCE] ADDITIONAL KWARGS:",
            getattr(message, "additional_kwargs", {}),
            flush=True
        )

        answer = self.output_parser.invoke(message)

        if isinstance(answer, str):

            answer = re.sub(
                r"<think>.*?</think>",
                "",
                answer,
                flags=re.DOTALL
            ).strip()

            for marker in (
                "Proposed answer:",
                "FINAL ANSWER:",
                "ANSWER:"
            ):

                if marker in answer:

                    idx = answer.rfind(marker)

                    answer = answer[
                        idx + len(marker):
                    ].strip()

                    break

        if not isinstance(answer, str):
            answer = ""

        print(
            "[CLAIM ASSISTANCE] PARSED ANSWER:",
            repr(answer),
            flush=True
        )

        return answer, llm_time

    # ---------------------------------------------------------
    # 10. GENERATE GENERAL RAG RESPONSE
    # ---------------------------------------------------------

    def generate_response(
        self,
        question,
        prompt_template,
        k=None,
        source=None
    ):

        start_time = time.time()

        print(
            "\n========== RAG DIAGNOSTICS ==========",
            flush=True
        )

        print(
            "[1] Starting document retrieval...",
            flush=True
        )

        if (
            prompt_template == RAG_PROMPT
            and self.is_broad_policy_question(question)
        ):

            results = self.retrieve_broad_policy_evidence(
                question=question,
                source=source
            )

        else:

            results = self.retrieve_documents(
                question,
                k=k,
                source=source
            )

        retrieval_time = time.time() - start_time

        print(
            f"[1] Retrieval completed: {len(results)} chunks "
            f"in {retrieval_time:.2f} seconds",
            flush=True
        )

        if not results:

            print(
                "[STOP] No policy documents were retrieved.",
                flush=True
            )

            return {
                "answer": (
                    "I couldn't find relevant information in "
                    "the selected policy document. Please check "
                    "the complete policy wording or ask the insurer."
                ),
                "sources": [],
                "confidence": self.calculate_confidence([])
            }

        print(
            "[2] Formatting retrieved context...",
            flush=True
        )

        context = self.format_context(results)

        print(
            f"[2] Context length: {len(context)} characters",
            flush=True
        )

        answer, llm_time = self.generate_llm_answer(
            prompt_template=prompt_template,
            context=context,
            question=question,
            label="RAG"
        )

        if not answer.strip():

            answer = (
                "I found relevant passages in your policy document, "
                "but the AI model did not generate a complete answer. "
                "Please try asking the question again in a simpler way."
            )

        response = {
            "answer": answer,
            "sources": self.extract_sources(results),
            "confidence": self.calculate_confidence(results)
        }

        total_time = time.time() - start_time

        print(
            f"[5] Retrieval time: {retrieval_time:.2f} seconds",
            flush=True
        )

        print(
            f"[5] LLM time: {llm_time:.2f} seconds",
            flush=True
        )

        print(
            f"[5] Total execution time: {total_time:.2f} seconds",
            flush=True
        )

        print(
            "========== RAG COMPLETE ==========\n",
            flush=True
        )

        return response

    # ---------------------------------------------------------
    # 11. AI ASSISTANT
    # ---------------------------------------------------------

    def ask_question(self, question, source=None):

        return self.generate_response(
            question=question,
            prompt_template=RAG_PROMPT,
            source=source
        )

    # ---------------------------------------------------------
    # 12. GET POLICY NAMES FROM FAISS
    # ---------------------------------------------------------

    def get_policy_names(self):

        policy_names = set()

        docstore = getattr(
            self.vector_store,
            "docstore",
            None
        )

        documents = getattr(
            docstore,
            "_dict",
            {}
        )

        for document in documents.values():

            source = document.metadata.get("source")

            if source:
                policy_names.add(source)

        return sorted(policy_names)

    # ---------------------------------------------------------
    # 13. RETRIEVE EVIDENCE FOR EACH COMPARISON CATEGORY
    # ---------------------------------------------------------

    def retrieve_comparison_evidence(self, policy_names):

        evidence = {}

        all_results = []

        print(
            "\n========== COMPARISON DIAGNOSTICS ==========",
            flush=True
        )

        for category, search_query in COMPARISON_CATEGORIES.items():

            evidence[category] = {}

            print(
                f"[COMPARISON] Retrieving: {category}",
                flush=True
            )

            for policy_name in policy_names:

                results = self.retrieve_documents(
                    question=search_query,
                    k=COMPARISON_TOP_K,
                    source=policy_name
                )

                results = sorted(
                    results,
                    key=lambda item: float(item[1])
                )

                evidence[category][policy_name] = results

                all_results.extend(results)

                print(
                    f"  {policy_name}: {len(results)} chunks",
                    flush=True
                )

        print(
            f"[COMPARISON] Total retrieved chunks: "
            f"{len(all_results)}",
            flush=True
        )

        return evidence, all_results

    # ---------------------------------------------------------
    # 14. BUILD CATEGORY-WISE COMPARISON CONTEXT
    # ---------------------------------------------------------

    def format_comparison_context(
        self,
        evidence,
        policy_names
    ):

        context_parts = []

        for category, policy_evidence in evidence.items():

            context_parts.append(
                f"\n{'=' * 65}\n"
                f"COMPARISON CATEGORY: {category}\n"
                f"{'=' * 65}\n"
            )

            for policy_name in policy_names:

                context_parts.append(
                    f"\nPOLICY DOCUMENT: {policy_name}\n"
                )

                results = policy_evidence.get(
                    policy_name,
                    []
                )

                if not results:

                    context_parts.append(
                        "No relevant passage was retrieved for "
                        "this category. This does not prove that "
                        "the policy excludes or does not provide "
                        "the benefit.\n"
                    )

                    continue

                for document, score in results:

                    page = document.metadata.get(
                        "page",
                        "Unknown"
                    )

                    context_parts.append(
                        f"""
SOURCE: {policy_name}
PAGE: {page}

EXTRACT:
{document.page_content}

"""
                    )

        return "\n".join(context_parts)

    # ---------------------------------------------------------
    # 15. COMPARE SELECTED POLICIES
    # ---------------------------------------------------------

    def compare_policies(self, question, policy_names=None):

        start_time = time.time()

        print(
            "\n========== POLICY COMPARISON STARTED ==========",
            flush=True
        )

        available_policies = self.get_policy_names()

        print(
            f"[COMPARISON] Available policies: {available_policies}",
            flush=True
        )

        if policy_names is None:

            selected_policies = available_policies

        else:

            selected_policies = list(
                dict.fromkeys(policy_names)
            )

        print(
            f"[COMPARISON] Selected policies: {selected_policies}",
            flush=True
        )

        if len(selected_policies) < 2:

            return {
                "answer": (
                    "Please select at least two different policy "
                    "documents to compare."
                ),
                "sources": [],
                "confidence": self.calculate_confidence([])
            }

        invalid_policies = [
            name
            for name in selected_policies
            if name not in available_policies
        ]

        if invalid_policies:

            return {
                "answer": (
                    "Some selected policy documents are not available "
                    "in the current knowledge base: "
                    + ", ".join(invalid_policies)
                    + ". Please refresh the policy list and try again."
                ),
                "sources": [],
                "confidence": self.calculate_confidence([])
            }

        evidence, all_results = self.retrieve_comparison_evidence(
            selected_policies
        )

        unique_results = self.deduplicate_results(
            all_results
        )

        print(
            f"[COMPARISON] Unique chunks: {len(unique_results)}",
            flush=True
        )

        if not unique_results:

            return {
                "answer": (
                    "No relevant policy information was retrieved "
                    "for the selected documents. Please check that "
                    "the policies have been indexed correctly."
                ),
                "sources": [],
                "confidence": self.calculate_confidence([])
            }

        print(
            "[COMPARISON] Formatting comparison context...",
            flush=True
        )

        context = self.format_comparison_context(
            evidence,
            selected_policies
        )

        print(
            f"[COMPARISON] Context length: {len(context)} characters",
            flush=True
        )

        answer, llm_time = self.generate_llm_answer(
            prompt_template=COMPARISON_PROMPT,
            context=context,
            question=question,
            label="COMPARISON"
        )

        if not answer.strip():

            answer = (
                "The policy passages were retrieved, but the AI "
                "model did not generate a complete comparison. "
                "Please try again with a shorter question."
            )

        response = {
            "answer": answer,
            "sources": self.extract_sources(unique_results),
            "confidence": self.calculate_confidence(unique_results)
        }

        print(
            f"[COMPARISON] LLM time: {llm_time:.2f} seconds",
            flush=True
        )

        print(
            f"[COMPARISON] Total time: "
            f"{time.time() - start_time:.2f} seconds",
            flush=True
        )

        print(
            "========== POLICY COMPARISON COMPLETE ==========\n",
            flush=True
        )

        return response

    # ---------------------------------------------------------
    # 16. POLICY ANALYSIS
    # ---------------------------------------------------------

    def analyze_policy(self, question, source=None):

        print(
            "[POLICY ANALYSIS] Starting...",
            flush=True
        )

        return self.generate_response(
            question=question,
            prompt_template=ANALYSIS_PROMPT,
            k=8,
            source=source
        )

    # ---------------------------------------------------------
    # 17. CLAIM DOCUMENT CHECKLIST
    # ---------------------------------------------------------

    def generate_claim_checklist(self, question, source=None):

        print(
            "\n========== CLAIM ASSISTANCE STARTED ==========",
            flush=True
        )

        start_time = time.time()

        # Retrieve passages only from the selected policy.
        print(
            "[CLAIM ASSISTANCE] Retrieving policy passages...",
            flush=True
        )

        results = self.retrieve_documents(
            question=question,
            k=8,
            source=source
        )

        print(
            f"[CLAIM ASSISTANCE] Retrieved {len(results)} passages.",
            flush=True
        )

        if not results:

            return {
                "answer": (
                    "I couldn't find relevant information in the "
                    "selected policy. Please check the policy wording "
                    "or contact the insurer for confirmation."
                ),
                "sources": [],
                "confidence": self.calculate_confidence([])
            }

        # Format retrieved policy evidence.
        context = self.format_context(results)

        print(
            f"[CLAIM ASSISTANCE] Context length: "
            f"{len(context)} characters",
            flush=True
        )

        # Use Claim Assistance's separate LLM configuration.
        answer, llm_time = self.generate_claim_llm_answer(
            context=context,
            question=question
        )

        if not answer.strip():

            answer = (
                "I found relevant passages in your selected policy, "
                "but the AI model could not generate a complete "
                "checklist. Please try again with a shorter question."
            )

        response = {
            "answer": answer,
            "sources": self.extract_sources(results),
            "confidence": self.calculate_confidence(results)
        }

        print(
            f"[CLAIM ASSISTANCE] LLM time: {llm_time:.2f} seconds",
            flush=True
        )

        print(
            f"[CLAIM ASSISTANCE] Total time: "
            f"{time.time() - start_time:.2f} seconds",
            flush=True
        )

        print(
            "========== CLAIM ASSISTANCE COMPLETE ==========\n",
            flush=True
        )

        return response
