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

    # Check for basic jewelry constraints
    chain_pts = geometry.get("chain_path", [])
    if not chain_pts or len(chain_pts) < 2:
        clarifications.append("The chain path is missing. Please provide a clear line for the necklace chain.")
        
    thickness = geometry.get("chain_thickness_mm", 0)
    if thickness > 0 and thickness < 1.0:
        violations.append({
            "type": "manufacturing_constraint",
            "message": "Chain thickness is less than 1.0mm. It might be too fragile to cast or print.",
            "severity": "high"
        })

    return violations, clarifications
