import sys
import os
import json
import logging

# Add the project root to sys.path so we can import config
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
if project_root not in sys.path:
    sys.path.append(project_root)

from app.config import settings

def run_3d_generation(site_id, geometry_json):
    geometry = json.loads(geometry_json)
    
    # Setup FreeCAD paths
    path = settings.FREECAD_BIN_PATH
    if path and path not in sys.path:
        sys.path.insert(0, path)
    os.environ['PATH'] = path + os.pathsep + os.environ['PATH']
    
    try:
        import FreeCAD
        import Part
        
        doc = FreeCAD.newDocument(f"Site_{site_id.replace('-', '_')}")
        
        # 1. Model Site Boundary (Flat Pad)
        boundary_data = geometry.get("boundary") or geometry.get("site_boundary", [])
        b_pts_raw = boundary_data.get("points", []) if isinstance(boundary_data, dict) else boundary_data
        if len(b_pts_raw) >= 3:
            pts = [FreeCAD.Vector(p["x"], p["y"], 0) for p in b_pts_raw]
            pts.append(pts[0])  # close loop
            boundary_wire = Part.makePolygon(pts)
            face = Part.Face(boundary_wire)
            # Extrude 0.1m just to give it a 3D surface
            boundary_base = face.extrude(FreeCAD.Vector(0, 0, 0.1))
            obj = doc.addObject("Part::Feature", "Site_Boundary")
            obj.Shape = boundary_base

        # 2. Model Buildings (Taller Pads)
        buildings = geometry.get("buildings", [])
        for i, bldg in enumerate(buildings):
            coords_raw = bldg.get("coordinates") or bldg.get("points", [])
            if len(coords_raw) >= 3:
                pts = [FreeCAD.Vector(p["x"], p["y"], 0.1) for p in coords_raw]
                pts.append(pts[0])
                wire = Part.makePolygon(pts)
                face = Part.Face(wire)
                # Extrude buildings up by 5m (approx 1-2 stories)
                bldg_shape = face.extrude(FreeCAD.Vector(0, 0, 5.0))
                obj = doc.addObject("Part::Feature", f"Building_{i+1}")
                obj.Shape = bldg_shape

        # 3. Model Pipelines (Pipes)
        pipelines = geometry.get("pipelines", [])
        for i, pipe in enumerate(pipelines):
            coords_raw = pipe.get("coordinates") or pipe.get("points", [])
            if len(coords_raw) >= 2:
                pts = [FreeCAD.Vector(p["x"], p["y"], -1.0) for p in coords_raw] # pipelines underground
                pipe_wire = Part.makePolygon(pts)
                # Sweep a circle to make it a pipe
                circle = Part.makeCircle(0.25, pts[0], FreeCAD.Vector(0,0,1))
                pipe_shape = pipe_wire.makePipe(circle)
                obj = doc.addObject("Part::Feature", f"Pipeline_{i+1}")
                obj.Shape = pipe_shape
        
        # 3. Export
        output_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}.step")
        os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
        Part.export(doc.Objects, output_path)
        FreeCAD.closeDocument(doc.Name)
        print(output_path)
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python worker_3d.py <site_id> <geometry_json>")
        sys.exit(1)
    run_3d_generation(sys.argv[1], sys.argv[2])
