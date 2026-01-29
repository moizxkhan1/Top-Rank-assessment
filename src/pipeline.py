from typing import Any, Dict

from .analyze.analyzer import analyze_extraction
from .extract.extractor import extract_brand_data
from .models import AnalysisResult
from .report.report_builder import build_markdown_report, build_no_presence_report


def run_extraction(domain: str) -> Dict[str, Any]:
    result = extract_brand_data(domain)
    return result.model_dump()


def run_analysis(extraction: Dict[str, Any]) -> Dict[str, Any]:
    # Skip analysis if no Amazon presence
    if not extraction.get("amazon_presence"):
        return _no_presence_analysis().model_dump()
    result = analyze_extraction(extraction)
    return result.model_dump()


def run_full(domain: str) -> Dict[str, Any]:
    extraction = extract_brand_data(domain)

    # Handle no Amazon presence
    if not extraction.amazon_presence:
        analysis = _no_presence_analysis()
        report = build_no_presence_report(extraction)
        return {
            "extraction": extraction.model_dump(),
            "analysis": analysis.model_dump(),
            "report_markdown": report,
        }

    analysis = analyze_extraction(extraction.model_dump())
    report = build_markdown_report(extraction, analysis)
    return {
        "extraction": extraction.model_dump(),
        "analysis": analysis.model_dump(),
        "report_markdown": report,
    }


def _no_presence_analysis() -> AnalysisResult:
    """Return empty analysis for brands with no Amazon presence."""
    return AnalysisResult(
        competitive_positioning="No Amazon presence detected for this brand.",
        opportunities=[],
        recommendations=[
            "Consider establishing an Amazon presence to reach more customers",
            "Research competitor products in your category on Amazon",
            "Evaluate Amazon FBA vs FBM fulfillment options"
        ],
        category_trends="Unable to analyze category trends without Amazon presence.",
        comparison_table=[],
    )
