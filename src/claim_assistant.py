class ClaimAssistant:

    def __init__(self, rag_engine):

        self.rag = rag_engine

    def generate_checklist(
        self,
        claim_type,
        claim_description=""
    ):

        question = f"""
        Generate a health insurance claim document checklist.

        CLAIM TYPE:
        {claim_type}

        ADDITIONAL DETAILS:
        {claim_description}

        Identify documents mentioned in the uploaded
        insurance policy.

        Include commonly requested documents where appropriate,
        but clearly label them as general guidance if they are
        not explicitly specified by the policy.

        Organize the result into:

        1. Essential documents.
        2. Medical documents.
        3. Payment-related documents.
        4. Insurance-related documents.
        5. Additional documents.
        6. Submission instructions.

        Mention source pages for policy-specific requirements.

        Do not invent deadlines or guarantee reimbursement.
        """

        return self.rag.generate_claim_checklist(question)

    def cashless_claim(self):

        return self.generate_checklist(
            claim_type="Cashless Hospitalization"
        )

    def reimbursement_claim(self):

        return self.generate_checklist(
            claim_type="Reimbursement"
        )

    def daycare_claim(self):

        return self.generate_checklist(
            claim_type="Daycare Procedure"
        )