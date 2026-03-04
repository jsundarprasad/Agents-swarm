"""Configuration constants and rules for the audit application."""

# Example compliance rules: key must appear in analyzed data
COMPLIANCE_RULES = {
    "transaction": "Every document should mention a transaction.",
    "date": "Document must contain a date field.",
}
