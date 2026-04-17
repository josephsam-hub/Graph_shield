# app/pdf/str_generator.py
# Re-exports generate_str_pdf from app.api.report for backward compatibility.
# The full implementation lives in app/api/report.py.
from app.api.report import generate_str_pdf

__all__ = ["generate_str_pdf"]
