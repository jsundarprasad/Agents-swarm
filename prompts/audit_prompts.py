"""Store prompt templates and static messages used by agents."""

AUDIT_INTRO = "Please upload the audit documents (PDFs) and describe the scope of the audit."
DOC_ANALYSIS_PROMPT = "Extract key information from the provided PDF files."
TXN_ANALYSIS_PROMPT = "Search for transactions and identify missing or unusual entries."
COMPLIANCE_PROMPT = "Verify that the supplied information adheres to compliance rules."
REPORT_PROMPT = "Generate a consolidated report based on all agent outputs."
