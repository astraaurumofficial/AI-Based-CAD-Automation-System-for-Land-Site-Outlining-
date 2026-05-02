import sys
import os
import logging
from ..config import settings

# Add FreeCAD to path
FREECAD_PATH = settings.FREECAD_BIN_PATH
if FREECAD_PATH and FREECAD_PATH not in sys.path:
    sys.path.insert(0, FREECAD_PATH)

# Add bin to PATH for DLLs (Critical on Windows)
os.environ["PATH"] = FREECAD_PATH + os.pathsep + os.environ["PATH"]

try:
    import FreeCAD
    import Part
except ImportError as e:
    logging.error(f"FreeCAD Import Error: {e}")
    FreeCAD = None
    Part = None

def generate_3d_preview(site_id: str, geometry: dict) -> str:
    """
    Generates a 3D model of the site and pipelines using FreeCAD.
    Returns the path to the generated GLB/STEP file.
    """
    if not FreeCAD or not Part:
        return ""

    # Create new document
    doc_name = f"Site_{site_id.replace('-', '_')}"
    doc = FreeCAD.newDocument(doc_name)
    
    try:
        # 1. Model the Site Boundary
        boundary_pts = geometry.get("boundary", [])
        if len(boundary_pts) >= 3:
            pts = [FreeCAD.Vector(p["x"], p["y"], 0) for p in boundary_pts]
            pts.append(pts[0]) # Close the loop
            wire = Part.makePolygon(pts)
            face = Part.Face(wire)
            # Extrude downwards to create a "plot" slab
            site_base = face.extrude(FreeCAD.Vector(0, 0, -0.5)) 
            obj = doc.addObject("Part::Feature", "Site_Boundary")
            obj.Shape = site_base
            obj.ViewObject.ShapeColor = (0.2, 0.2, 0.2) # Dark Gray

        # 2. Model the Pipelines
        pipelines = geometry.get("pipelines", [])
        for i, p_data in enumerate(pipelines):
            coords = p_data.get("coordinates", [])
            type_code = p_data.get("type_code", "GENERIC")
            
            if len(coords) >= 2:
                # Elevate slightly above ground
                line_pts = [FreeCAD.Vector(c["x"], c["y"], 0.1) for c in coords]
                pipe_wire = Part.makePolygon(line_pts)
                
                # Create a circular profile for the pipe
                # Radius depends on type (placeholder logic)
                radius = 0.1 if "GAS" in type_code.upper() else 0.15
                
                # Create a small disc at the start to sweep
                # Note: For complex paths, makePipe is usually robust
                circle = Part.makeCircle(radius, line_pts[0], FreeCAD.Vector(0, 0, 1))
                pipe_shape = pipe_wire.makePipe(circle)
                
                pipe_obj = doc.addObject("Part::Feature", f"Pipe_{type_code}_{i}")
                pipe_obj.Shape = pipe_shape
                
                # Assign colors based on type
                if "WATER" in type_code.upper():
                    pipe_obj.ViewObject.ShapeColor = (0.0, 0.5, 1.0) # Blue
                elif "GAS" in type_code.upper():
                    pipe_obj.ViewObject.ShapeColor = (1.0, 0.8, 0.0) # Yellow
                else:
                    pipe_obj.ViewObject.ShapeColor = (1.0, 0.0, 0.0) # Red

        # 3. Export
        os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
        # We try GLB first, fallback to STEP for engineering precision
        glb_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}.glb")
        
        # FreeCAD 1.1 has built-in GLTF export in headless if compiled with it
        # doc.exportObjects(doc.Objects, glb_path)
        
        # For maximum compatibility in headless environments, STEP is very safe
        step_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}.step")
        Part.export(doc.Objects, step_path)
        
        # If the user specifically wants web-ready GLB, we might need a converter
        # but for now, we'll provide the STEP file which FreeCAD can open lively.
        
        FreeCAD.closeDocument(doc.Name)
        return step_path

    except Exception as e:
        logging.error(f"FreeCAD Generation Error for {site_id}: {str(e)}")
        if doc: FreeCAD.closeDocument(doc.Name)
        return ""
