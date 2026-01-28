from ..models import AnalysisResult, ExtractionResult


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
        # Get headers from first row keys
        headers = list(analysis.comparison_table[0].keys())
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
        for row in analysis.comparison_table:
            values = [str(row.get(h, "-")) for h in headers]
            lines.append("| " + " | ".join(values) + " |")

    return "\n".join(lines)
