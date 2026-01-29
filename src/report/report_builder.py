from ..models import AnalysisResult, ExtractionResult


def build_no_presence_report(extraction: ExtractionResult) -> str:
    """Build a report for brands with no Amazon presence."""
    lines = [
        f"# Amazon Marketplace Report: {extraction.brand_name}",
        "",
        "## Summary",
        "",
        f"**No Amazon presence detected for {extraction.brand_name}.**",
        "",
        f"Domain: {extraction.brand_domain}",
        f"Data Source: {extraction.source}",
        "",
        "## Next Steps",
        "",
        "- Consider establishing an Amazon presence to reach more customers",
        "- Research competitor products in your category on Amazon",
        "- Evaluate Amazon FBA vs FBM fulfillment options",
        "",
        "## Notes",
        "",
        "This brand does not appear to have products listed on Amazon, ",
        "or the brand name could not be matched to any Amazon listings. ",
        "Manual verification is recommended.",
    ]
    return "\n".join(lines)


def build_markdown_report(extraction: ExtractionResult, analysis: AnalysisResult) -> str:
    lines = []
    lines.append(f"# Amazon Marketplace Report: {extraction.brand_name}")
    lines.append("")
    lines.append("## Overview")
    lines.append(analysis.competitive_positioning)
    lines.append("")
    lines.append("## Top Products")
    lines.append("| Product | Price | Rating | Reviews | Link |")
    lines.append("| --- | --- | --- | --- | --- |")
    for product in extraction.top_products:
        lines.append(
            f"| {product.title or '-'} | {product.price or '-'} | {product.rating or '-'} | "
            f"{product.reviews or '-'} | {product.link or '-'} |"
        )
    lines.append("")
    lines.append("## Opportunities")
    for item in analysis.opportunities:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Recommendations")
    for item in analysis.recommendations:
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Category Trends")
    lines.append(analysis.category_trends)

    # Render comparison table if present
    if analysis.comparison_table:
        lines.append("")
        lines.append("## Competitive Comparison")
        headers = ["Product", "Price", "Rating", "Reviews", "Notes"]
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
        for row in analysis.comparison_table:
            # Handle both Pydantic model and dict
            if hasattr(row, "model_dump"):
                row = row.model_dump()
            values = [
                str(row.get("product", "-")),
                str(row.get("price", "-")),
                str(row.get("rating", "-")),
                str(row.get("reviews", "-")),
                str(row.get("notes", "-")),
            ]
            lines.append("| " + " | ".join(values) + " |")

    return "\n".join(lines)
