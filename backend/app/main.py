import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Ensure engine path is accessible
sys.path.append(str(Path(__file__).resolve().parents[2]))

from engine.core.decision_engine import MoroccoDecisionEngine

app = FastAPI(
    title="Market Reviewer API",
    description="E-Commerce Market Intelligence & Decision Engine API for the Moroccan Ecosystem",
    version="1.0.0",
)

engine = MoroccoDecisionEngine()


class ProductAnalysisRequest(BaseModel):
    product_name: str
    price: float
    category: str
    ai_success_score: float = 0.80


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "Market Reviewer API", "version": "1.0.0"}


@app.post("/api/v1/analyze")
def analyze_product(request: ProductAnalysisRequest):
    try:
        results = engine.analyze_product(
            product_name=request.product_name,
            category=request.category,
            price_mad=request.price,
            ai_success_score=request.ai_success_score,
        )
        return {"status": "success", "data": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/categories")
def get_categories():
    categories = list(engine.category_intelligence.keys())
    return {"status": "success", "categories": categories}
