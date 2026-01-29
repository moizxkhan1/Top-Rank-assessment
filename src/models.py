from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class Product(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Optional[str] = None
    asin: Optional[str] = None
    price: Optional[Any] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    link: Optional[str] = None
    position: Optional[int] = None
    verified: bool = False  # True if confirmed to belong to the brand


class ExtractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    brand_domain: str
    brand_name: str
    amazon_presence: bool
    confidence: str
    primary_category: Optional[str] = None
    estimated_product_count: Optional[int] = None
    top_products: List[Product] = Field(default_factory=list)
    source: str


class ComparisonRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product: str
    price: str
    rating: str
    reviews: str
    notes: str


class AnalysisResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    competitive_positioning: str
    opportunities: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    category_trends: str
    comparison_table: List[ComparisonRow] = Field(default_factory=list)
