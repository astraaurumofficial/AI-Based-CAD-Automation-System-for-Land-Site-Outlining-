from typing import Dict, Any, Tuple, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from shapely.geometry import Polygon, LineString, Point

from ..models.regulation import Regulation, RegulationScope
from ..models.land_usage import LandUsageRestriction
from ..models.pipeline import PipelineType

async def validate_geometry(
    db: AsyncSession, 
    geometry: Dict[str, Any], 
    district: str = None, 
    taluk: str = None,
    land_usage_code: str = None
) -> Tuple[List[Dict[str, str]], List[str]]:
    violations = []
    clarifications = []
    
    # 1. AI-driven clarifications from extraction
    unclear = geometry.get("unclear_regions", [])
    for region in unclear:
        clarifications.append(f"AI Observation: {region.get('description')} -> {region.get('suggested_question')}")

    # 2. Check for basic land site constraints
    boundary_data = geometry.get("boundary") or geometry.get("site_boundary", [])
    if isinstance(boundary_data, dict) and "points" in boundary_data:
        boundary_pts = boundary_data["points"]
    else:
        boundary_pts = boundary_data
        
    if not boundary_pts or len(boundary_pts) < 3:
        clarifications.append("The site boundary is missing or incomplete. Please clarify the property lines.")
        
    pipelines = geometry.get("pipelines", [])
    for pipe in pipelines:
        pipe_type = pipe.get("type_code") or pipe.get("type", "UNKNOWN")
        coords = pipe.get("coordinates") or pipe.get("points", [])
        if len(coords) < 2:
            violations.append({
                "type": "geometry_error",
                "message": f"Pipeline of type {pipe_type} has insufficient coordinate points.",
                "severity": "medium"
            })
            clarifications.append(f"The pipeline of type {pipe_type} is unclear. Please describe its path or re-upload a clearer sketch.")
            
    # Dummy check for pipeline intersection or proximity (basic rule engine)
    if len(pipelines) > 1:
        violations.append({
            "type": "spacing_error",
            "message": "Multiple pipelines detected. Ensure required 2.5m separation between utilities.",
            "severity": "high"
        })
        
    return violations, clarifications
