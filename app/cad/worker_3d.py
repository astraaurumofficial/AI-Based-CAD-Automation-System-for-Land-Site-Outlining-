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
        
        # 1. Model Chain
        chain_pts_data = geometry.get("chain_path", [])
        if len(chain_pts_data) >= 2:
            pts = [FreeCAD.Vector(p["x"], p["y"], 0) for p in chain_pts_data]
            chain_wire = Part.makePolygon(pts)
            thickness = geometry.get("chain_thickness_mm", 2.0)
            circle = Part.makeCircle(max(0.1, thickness / 2.0), pts[0], FreeCAD.Vector(0, 0, 1))
            chain_shape = chain_wire.makePipe(circle)
            obj = doc.addObject("Part::Feature", "Chain")
            obj.Shape = chain_shape
            
        # 2. Model Pendant
        pendant_pts = geometry.get("pendant_boundary", [])
        if len(pendant_pts) >= 3:
            pts = [FreeCAD.Vector(p["x"], p["y"], -1.0) for p in pendant_pts]
            pts.append(pts[0])
            wire = Part.makePolygon(pts)
            face = Part.Face(wire)
            pendant_base = face.extrude(FreeCAD.Vector(0, 0, 2.0))
            obj = doc.addObject("Part::Feature", "Pendant")
            obj.Shape = pendant_base

        # 3. Model Gems
        gems = geometry.get("gems", [])
        for i, gem in enumerate(gems):
            center = gem.get("center", {"x": 0, "y": 0})
            radius = gem.get("radius_mm", 3.0)
            sphere = Part.makeSphere(radius, FreeCAD.Vector(center["x"], center["y"], 1.0))
            gem_obj = doc.addObject("Part::Feature", f"Gem_{i}")
            gem_obj.Shape = sphere
        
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
