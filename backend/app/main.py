import os
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException, Security, Depends, status
from fastapi.security import APIKeyHeader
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

# API Key Authentication Header
API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str = Security(API_KEY_HEADER)):
    """
    Validates X-API-Key header against API_KEY environment variable.
    """
    require_auth = os.getenv("REQUIRE_AUTH", "false").lower() == "true"
    expected_key = os.getenv("API_KEY")

    if require_auth:
        if not api_key or not expected_key or api_key != expected_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing X-API-Key header."
            )
    return api_key


class ProductAnalysisRequest(BaseModel):
    product_name: str
    price: float
    category: str
    ai_success_score: float = 0.80


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Market Reviewer API",
        "version": "1.0.0",
        "auth_enabled": os.getenv("REQUIRE_AUTH", "false").lower() == "true"
    }


@app.post("/api/v1/analyze", dependencies=[Depends(verify_api_key)])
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


@app.get("/api/v1/categories", dependencies=[Depends(verify_api_key)])
def get_categories():
    categories = list(engine.category_intelligence.keys())
    return {"status": "success", "categories": categories}
