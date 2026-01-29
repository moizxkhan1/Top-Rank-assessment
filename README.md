# TopRank

An automated AI pipeline that transforms a brand domain into Amazon marketplace insights. Enter a domain, get a complete analysis report with competitive positioning, opportunities, and recommendations.

## Table of Contents

1. [Setup Instructions](#setup-instructions)
2. [Running the Pipeline](#running-the-pipeline)
3. [Running Steps Independently](#running-steps-independently)
4. [Tool Selection](#tool-selection)
5. [LLM Choice](#llm-choice)
6. [Methodology and Prompt Strategy](#methodology-and-prompt-strategy)
7. [Example JSON Between Steps](#example-json-between-steps)
8. [Production Recommendations](#production-recommendations)
9. [Time Log](#time-log)

## Setup Instructions

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git Bash (Windows) or Bash (macOS/Linux)

### API Keys Required

You will need API keys from the following services:

| Service  | Purpose                              | Free Tier          |
| -------- | ------------------------------------ | ------------------ |
| SerpAPI  | Amazon product search                | 100 searches/month |
| RapidAPI | Amazon Real-time Data API (fallback) | 100 requests/month |
| OpenAI   | GPT model for analysis               | Pay as you go      |

### Installation

1. Clone the repository:

```bash
git clone <repository-url>
cd TopRank
```

2. Copy the environment template and add your API keys:

```bash
cp .env.example .env
```

3. Edit `.env` and fill in your keys:

```
SERPAPI_API_KEY=your_serpapi_key_here
RAPIDAPI_KEY=your_rapidapi_key_here
RAPIDAPI_HOST=real-time-amazon-data.p.rapidapi.com
OPENAI_API_KEY=your_openai_key_here
OPENAI_MODEL=gpt-5-mini-2025-08-07
```

4. Run the server:

```bash
./run.sh
```

The script will automatically create a virtual environment, install dependencies, and start the FastAPI server on port 8000.

## Running the Pipeline

### Web Interface

Open your browser and go to:

```
http://localhost:8000
```

Enter a brand domain (e.g., patagonia.com) and click Analyze Brand. The pipeline will run through three steps:

1. Data Extraction: Fetches product data from Amazon
2. AI Analysis: Generates strategic insights using GPT
3. Report Generation: Produces the final formatted report

### CLI

You can also run the full pipeline from the command line:

```bash
python -m src.cli run --domain patagonia.com
```

This outputs a JSON object containing extraction results, analysis results, and the markdown report.

## Running Steps Independently

Each step can be run separately for testing and debugging purposes.

### Step 1: Extraction Only

```bash
python -m src.cli extract --domain patagonia.com > extraction.json
```

This fetches Amazon data for the brand and saves it to a JSON file.

### Step 2: Analysis Only

```bash
python -m src.cli analyze --input extraction.json
```

This takes the extraction JSON and generates strategic insights.

## Tool Selection

### Amazon Data APIs

I selected SerpAPI as the primary data source and RapidAPI Amazon Real-time Data API as the fallback.

**SerpAPI**

SerpAPI was chosen as the primary option because it is explicitly mentioned in the assessment brief, making it a safe and expected choice. It provides clean, structured JSON responses that require minimal parsing. The documentation is excellent and the free tier of 100 searches per month is sufficient for development and demonstration purposes.

**RapidAPI Amazon Real-time Data API**

This API serves as the fallback when SerpAPI fails or returns no results. It has high ratings on the RapidAPI marketplace, reliable uptime, and positive user feedback. The response format includes additional metadata like sales volume which can enrich the analysis.

**Why Two APIs?**

Using a fallback strategy ensures the pipeline remains functional even when one service experiences issues. This approach improves reliability without requiring payment for premium tiers.

### Request Flow

1. Pipeline attempts SerpAPI first
2. If SerpAPI fails or returns empty results, falls back to RapidAPI
3. Results are normalized to a common schema regardless of source

## LLM Choice

I chose OpenAI GPT 5 Mini (gpt-5-mini-2025-08-07) for the analysis step.

**Why GPT 5 Mini instead of Claude?**

I did not have access to the Claude API at the time of development. GPT 5 Mini is a capable small model that performs well for structured analysis tasks. It balances cost efficiency with output quality, making it suitable for this assessment.

**Easy to Switch**

The codebase is designed to make LLM switching straightforward. The model is configured via environment variable (OPENAI_MODEL), and the analyzer module is isolated from the rest of the pipeline. To switch to Claude or another provider:

1. Update the analyzer.py file to use the Anthropic SDK
2. Change the environment variables
3. Adjust the prompt format if needed

The rest of the pipeline (extraction, report generation, UI) remains unchanged.

## Methodology and Prompt Strategy

### Pipeline Architecture

The pipeline follows a three stage flow:

```
Domain Input -> Extraction -> Analysis -> Report Output
```

Each stage is modular and can operate independently, but they flow automatically when using the full pipeline endpoint.

### Extraction Strategy

1. Parse and normalize the input domain
2. Extract brand name from domain (e.g., patagonia.com becomes patagonia)
3. Search Amazon using the brand name as query
4. Normalize results to a consistent Product schema
5. Calculate confidence based on result count (high if 5 or more, medium if 2 or more, low otherwise)
6. Return structured ExtractionResult

### Analysis Prompt Strategy

The prompt is designed to produce consistent, structured output:

1. System role: Amazon marketplace strategist
2. Clear instruction to return only valid JSON matching the schema
3. Schema definition included in the prompt so the model knows the expected format
4. Extraction data passed as context for the model to analyze

The prompt requests specific fields: competitive positioning summary, list of opportunities, list of recommendations, category trends overview, and a comparison table.

I use structured output parsing to ensure the response matches the Pydantic schema exactly. This eliminates parsing errors and guarantees type safety.

### Report Generation

The report builder takes extraction and analysis results and produces a markdown document with:

1. Brand overview section
2. Top products table
3. Opportunities list
4. Recommendations list
5. Category trends section
6. Competitive comparison table (if analysis includes one)

## Example JSON Between Steps

### Extraction Output (Step 1)

```json
{
  "brand_domain": "patagonia.com",
  "brand_name": "patagonia",
  "amazon_presence": true,
  "confidence": "high",
  "primary_category": "Clothing",
  "estimated_product_count": 1000,
  "top_products": [
    {
      "title": "Patagonia Men's Better Sweater Fleece Jacket",
      "asin": "B07XYZ1234",
      "price": "$139.00",
      "rating": 4.7,
      "reviews": 2543,
      "link": "https://amazon.com/dp/B07XYZ1234",
      "position": 1
    },
    {
      "title": "Patagonia Black Hole Duffel Bag 55L",
      "asin": "B08ABC5678",
      "price": "$169.00",
      "rating": 4.8,
      "reviews": 1876,
      "link": "https://amazon.com/dp/B08ABC5678",
      "position": 2
    }
  ],
  "source": "serpapi"
}
```

### Analysis Output (Step 2)

```json
{
  "competitive_positioning": "Patagonia maintains a strong premium position in the outdoor apparel market on Amazon. Their products command higher prices than competitors while maintaining excellent ratings, indicating strong brand loyalty and perceived value.",
  "opportunities": [
    "Expand product variations in top performing categories like fleece jackets",
    "Increase presence in emerging categories like sustainable accessories",
    "Leverage high review counts for social proof in marketing"
  ],
  "recommendations": [
    "Optimize product titles with relevant keywords to improve search visibility",
    "Consider A+ Content to showcase sustainability messaging",
    "Bundle complementary products to increase average order value",
    "Monitor competitor pricing in the $100 to $150 range"
  ],
  "category_trends": "The outdoor apparel category shows growing consumer interest in sustainable and recycled materials. Fleece products remain strong performers year round. Bag and luggage accessories are gaining traction as travel rebounds.",
  "comparison_table": [
    {
      "product": "Better Sweater Jacket",
      "price": "$139",
      "rating": "4.7",
      "reviews": "2543",
      "notes": "Top seller, high margin"
    },
    {
      "product": "Black Hole Duffel",
      "price": "$169",
      "rating": "4.8",
      "reviews": "1876",
      "notes": "Strong in travel segment"
    }
  ]
}
```

## Production Recommendations

### Containerization

For production deployment, containerize the application using Docker:

1. Create a Dockerfile with Python base image
2. Install dependencies from requirements.txt
3. Copy source code and set environment variables
4. Expose port 8000 and run uvicorn

This allows consistent deployment across environments and easy scaling with orchestration tools like Kubernetes.

### Cost Optimization

For production workloads with high volume:

1. Use a smaller, faster model (like GPT 5 Mini) for initial extraction structuring
2. Reserve larger models (Claude or GPT 4) only for final analysis when higher quality insights are needed
3. Implement aggressive caching for repeated brand queries
4. Consider batch processing for bulk analysis jobs

### Caching Strategy

The current implementation uses in memory TTL cache (2 minutes). For production:

1. Replace with Redis for distributed caching across instances
2. Increase TTL for stable data (product info changes slowly)
3. Cache at multiple levels (API responses, extraction results, analysis results)
4. Implement cache invalidation based on data freshness requirements

### Rate Limiting

Add rate limiting to protect against abuse:

1. Implement per IP rate limits on the API
2. Add queue based processing for burst traffic
3. Monitor API quota usage and alert before limits are reached

### Monitoring

Add observability for production:

1. Structured logging with correlation IDs
2. Metrics for latency, error rates, and API quota usage
3. Alerting for failures and performance degradation
4. Dashboard for pipeline health visualization

### Security

1. Move API keys to a secrets manager (AWS Secrets Manager, HashiCorp Vault)
2. Add authentication to the API endpoints
3. Implement input validation and sanitization
4. Enable HTTPS in production

### Scaling

The stateless design allows horizontal scaling:

1. Run multiple container instances behind a load balancer
2. Use shared Redis cache for consistency
3. Consider async processing with task queues for long running analyses

## Time Log

Total time spent: 2.5 hours
