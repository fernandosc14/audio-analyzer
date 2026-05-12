from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class AnalysisResponse(BaseModel):
    genre: str
    score: int
    score_label: Optional[str] = None
    source_path: Optional[str] = None
    source_filename: Optional[str] = None
    features: Dict[str, Any]
    score_breakdown: Dict[str, Any]
    genre_cfg: Optional[Dict[str, Any]] = None
    metrics: Optional[Dict[str, Any]] = None
    issues: Optional[List[Dict[str, Any]]] = None
    suggestions: Optional[List[Any]] = None
    suggestions_source: Optional[str] = None
    ai_suggestions: Optional[List[Any]] = None

class FixResponse(BaseModel):
    fixed_path: str
    applied_fixes: List[str]
    fix_applied: Optional[bool] = None
    original_analysis: Dict[str, Any]
    fixed_analysis: Dict[str, Any]
    original_score: int
    fixed_score: int
    issues: Optional[List[Dict[str, Any]]] = None
    fixed_issues: Optional[List[Dict[str, Any]]] = None
