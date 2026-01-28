from typing import Any, Dict

from .analyze.analyzer import analyze_extraction
from .extract.extractor import extract_brand_data
from .report.report_builder import build_markdown_report


def run_extraction(domain: str) -> Dict[str, Any]:
    result = extract_brand_data(domain)
    return result.model_dump()


def run_analysis(extraction: Dict[str, Any]) -> Dict[str, Any]:
    result = analyze_extraction(extraction)
    return result.model_dump()


def run_full(domain: str) -> Dict[str, Any]:
    extraction = extract_brand_data(domain)
    analysis = analyze_extraction(extraction.model_dump())
    report = build_markdown_report(extraction, analysis)
    return {
        "extraction": extraction.model_dump(),
        "analysis": analysis.model_dump(),
        "report_markdown": report,
    }
