import os
import subprocess
import shutil
import ezdxf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

from ..config import settings

# --- ODA File Converter helper ---
_ODA_CANDIDATES = [
    r"C:\Program Files\ODA\ODAFileConverter\ODAFileConverter.exe",
    r"C:\Program Files (x86)\ODA\ODAFileConverter\ODAFileConverter.exe",
    r"C:\ODA\ODAFileConverter\ODAFileConverter.exe",
]

def _find_oda() -> str | None:
    """Return the path to ODAFileConverter.exe if installed, else None."""
    for p in _ODA_CANDIDATES:
        if os.path.exists(p):
            return p
    return shutil.which("ODAFileConverter")

def _convert_dxf_to_dwg(dxf_path: str) -> str:
    """
    Convert a DXF file to DWG using ODA File Converter.
    Falls back to copying the DXF as .dwg if ODA is not installed.
    Returns the DWG file path.
    """
    dwg_path = dxf_path.replace(".dxf", ".dwg")
    
    oda = _find_oda()
    if not oda:
        # ODA not installed: copy DXF content as .dwg (compatible with AutoCAD)
        shutil.copy2(dxf_path, dwg_path)
        print(f"ODA not found — copied DXF as DWG: {dwg_path}")
        return dwg_path

    out_dir = os.path.dirname(dxf_path)

    # ODA CLI: ODAFileConverter <input_dir> <output_dir> <version> <type> <recurse> <audit> [filter]
    cmd = [
        oda,
        out_dir,        # input folder
        out_dir,        # output folder (same dir)
        "ACAD2018",     # DWG version
        "DWG",          # output format
        "0",            # recurse subfolders: no
        "1",            # audit: yes
        os.path.basename(dxf_path),  # file filter
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if os.path.exists(dwg_path):
            os.remove(dxf_path)  # clean up intermediate DXF
            return dwg_path
        else:
            print(f"ODA conversion output: {result.stdout} {result.stderr}")
            # Fallback: copy as .dwg
            shutil.copy2(dxf_path, dwg_path)
            return dwg_path
    except Exception as e:
        print(f"ODA conversion error: {e}")
        shutil.copy2(dxf_path, dwg_path)
        return dwg_path

def generate_cad(site_id: str, geometry: dict, site_info: dict, violations: list = None) -> tuple[str, str, str]:
    """
    Generates professional CAD files and a PDF report.
    Returns (dxf_path, dwg_path, pdf_path).
    """
    violations = violations or []
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    
    # 1. Setup CAD Layers & Styles
    doc.layers.add("BOUNDARY", color=7)
    doc.layers.add("SPECIAL_AREAS", color=4)
    doc.layers.add("INTERIOR_LINES", color=8)
    
    # Define DASHED linetype if not present
    if "DASHED" not in doc.linetypes:
        doc.linetypes.new("DASHED", dxfattribs={"description": "Dashed ---", "pattern": [2.0, 1.0, -1.0]})
    
    # 2. Draw Geometry in CAD
    boundary_data = geometry.get("boundary") or geometry.get("site_boundary", [])
    b_pts_raw = boundary_data.get("points", []) if isinstance(boundary_data, dict) else boundary_data
    b_pts_cad = []
    if b_pts_raw:
        b_pts_cad = [(pt["x"], pt["y"]) for pt in b_pts_raw]
        msp.add_lwpolyline(b_pts_cad, close=True, dxfattribs={"layer": "BOUNDARY"})

    pipelines = geometry.get("pipelines", [])
    for idx, pipe in enumerate(pipelines):
        pipe_type = pipe.get("type_code") or pipe.get("type", "UNKNOWN")
        coords_raw = pipe.get("coordinates") or pipe.get("points", [])
        if len(coords_raw) >= 2:
            p_pts = [(pt["x"], pt["y"]) for pt in coords_raw]
            msp.add_lwpolyline(p_pts, dxfattribs={"layer": "PIPELINES"})
                
    buildings = geometry.get("buildings", [])
    for idx, bldg in enumerate(buildings):
        coords_raw = bldg.get("coordinates") or bldg.get("points", [])
        if len(coords_raw) >= 3:
            bldg_pts = [(pt["x"], pt["y"]) for pt in coords_raw]
            msp.add_lwpolyline(bldg_pts, close=True, dxfattribs={"layer": "BUILDINGS"})

    special_areas = geometry.get("special_areas", [])
    for idx, area in enumerate(special_areas):
        label = area.get("label", "AREA")
        coords_raw = area.get("coordinates") or area.get("points", [])
        if len(coords_raw) >= 3:
            pts = [(pt["x"], pt["y"]) for pt in coords_raw]
            # Use color 4 (cyan) for special areas
            msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "SPECIAL_AREAS", "color": 4})
            # Add text label in the middle (approximate)
            center_x = sum(p[0] for p in pts) / len(pts)
            center_y = sum(p[1] for p in pts) / len(pts)
            msp.add_text(label, dxfattribs={"layer": "SPECIAL_AREAS", "height": 2.5, "insert": (center_x, center_y)})

    interior_lines = geometry.get("interior_lines", [])
    for idx, line in enumerate(interior_lines):
        coords_raw = line.get("coordinates") or line.get("points", [])
        if len(coords_raw) >= 2:
            pts = [(pt["x"], pt["y"]) for pt in coords_raw]
            # Use color 8 (grey) for interior/triangulation lines
            msp.add_lwpolyline(pts, dxfattribs={"layer": "INTERIOR_LINES", "color": 8, "linetype": "DASHED"})

    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    dxf_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}.dxf")
    pdf_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}.pdf")
    img_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}_preview.png")
    

    # 3. Create Visualization Image for PDF
    try:
        fig, ax = plt.subplots(figsize=(8, 6))

        if b_pts_cad:
            xs, ys = zip(*b_pts_cad)
            ax.plot(list(xs) + [xs[0]], list(ys) + [ys[0]], 'b-', label='Site Boundary', linewidth=2)

        for idx, pipe in enumerate(pipelines):
            pipe_type = pipe.get("type_code") or pipe.get("type", "UNKNOWN")
            coords_raw = pipe.get("coordinates") or pipe.get("points", [])
            if len(coords_raw) >= 2:
                p_pts = [(pt["x"], pt["y"]) for pt in coords_raw]
                xs, ys = zip(*p_pts)
                ax.plot(xs, ys, 'r--', label=f'Pipeline ({pipe_type})' if idx == 0 else None, linewidth=2)
                
        for idx, bldg in enumerate(buildings):
            coords_raw = bldg.get("coordinates") or bldg.get("points", [])
            if len(coords_raw) >= 3:
                bldg_pts = [(pt["x"], pt["y"]) for pt in coords_raw]
                xs, ys = zip(*bldg_pts)
                ax.plot(list(xs) + [xs[0]], list(ys) + [ys[0]], 'k-', label='Building' if idx == 0 else None, linewidth=1.5)

        for idx, area in enumerate(special_areas):
            label = area.get("label", "Area")
            coords_raw = area.get("coordinates") or area.get("points", [])
            if len(coords_raw) >= 3:
                pts = [(pt["x"], pt["y"]) for pt in coords_raw]
                xs, ys = zip(*pts)
                ax.fill(list(xs) + [xs[0]], list(ys) + [ys[0]], alpha=0.3, label=label if idx == 0 else None)

        for idx, line in enumerate(interior_lines):
            coords_raw = line.get("coordinates") or line.get("points", [])
            if len(coords_raw) >= 2:
                pts = [(pt["x"], pt["y"]) for pt in coords_raw]
                xs, ys = zip(*pts)
                ax.plot(xs, ys, color='gray', linestyle=':', linewidth=0.8, label='Interior Lines' if idx == 0 else None)

        ax.legend()
        ax.set_title(f"Site Layout: {site_info.get('name', 'N/A')}")
        ax.axis('equal')
        fig.savefig(img_path, dpi=150, bbox_inches='tight')
        plt.close(fig)
    except Exception as e:
        print(f"Viz Error: {e}")
        img_path = None
    
    doc.saveas(dxf_path)
    # Convert DXF -> DWG (uses ODA File Converter if available)
    dwg_path = _convert_dxf_to_dwg(dxf_path)

    # 4. Generate Professional PDF Report
    try:
        report = SimpleDocTemplate(pdf_path, pagesize=A4)
        styles = getSampleStyleSheet()
        elements = []
        
        # Title
        elements.append(Paragraph(f"CAD Automation System - Site Report", styles['Title']))
        elements.append(Spacer(1, 12))
        
        # REVIEW REQUIRED Banner (only if violations exist)
        if violations:
            review_style = ParagraphStyle(
                'ReviewBanner',
                parent=styles['Normal'],
                fontSize=13,
                fontName='Helvetica-Bold',
                textColor=colors.white,
                backColor=colors.HexColor("#cc0000"),
                borderPadding=(10, 12, 10, 12),
                spaceAfter=12,
                spaceBefore=4,
                alignment=1,  # Center
                leading=18,
            )
            elements.append(Paragraph(
                "*** REVIEW REQUIRED  --  REGULATORY VIOLATIONS DETECTED  --  DRAFT FILES ONLY ***",
                review_style
            ))
            elements.append(Spacer(1, 8))
        
        # Site Info Table
        status_text = site_info.get("status", "N/A")
        # Keep table status short to avoid overflow
        if "REVIEW" in status_text or "Violations" in status_text:
            table_status = "REVIEW REQUIRED"
        else:
            table_status = status_text
            
        data = [
            ["Site Name:", site_info.get("name", "N/A"), "Date:", datetime.now().strftime("%Y-%m-%d")],
            ["District:",  site_info.get("district", "N/A"), "Taluk:", site_info.get("taluk", "N/A")],
            ["Survey No:", site_info.get("survey_number", "N/A"), "Status:", table_status]
        ]
        t = Table(data, colWidths=[80, 155, 65, 155])
        t.setStyle(TableStyle([
            ('GRID',       (0,0), (-1,-1), 0.5, colors.grey),
            ('BACKGROUND', (0,0), (0,-1), colors.whitesmoke),
            ('BACKGROUND', (2,0), (2,-1), colors.whitesmoke),
            ('FONTNAME',   (0,0), (-1,-1), 'Helvetica'),
            ('FONTNAME',   (0,0), (0,-1), 'Helvetica-Bold'),
            ('FONTNAME',   (2,0), (2,-1), 'Helvetica-Bold'),
            ('FONTSIZE',   (0,0), (-1,-1), 10),
            ('TEXTCOLOR',  (3,2), (3,2), colors.HexColor("#cc0000") if table_status == "REVIEW REQUIRED" else colors.black),
            ('FONTNAME',   (3,2), (3,2), 'Helvetica-Bold' if table_status == "REVIEW REQUIRED" else 'Helvetica'),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 20))
        
        # Visualization
        if img_path and os.path.exists(img_path):
            elements.append(Paragraph("Site Layout Visualization", styles['Heading2']))
            elements.append(Image(img_path, width=450, height=300))
            elements.append(Spacer(1, 20))
            
        # Violations Table
        if violations:
            elements.append(Paragraph("Regulatory Violations Detected", styles['Heading2']))
            v_data = [["Type", "Message", "Severity"]]
            for v in violations:
                sev = v.get("severity", "medium").upper()
                v_data.append([v.get("type"), v.get("message"), sev])
            
            vt = Table(v_data, colWidths=[100, 300, 70])
            vt.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('FONTSIZE', (0,0), (-1,-1), 9),
                ('ALIGN', (2,0), (2,-1), 'CENTER'),
            ]))
            # Apply severity colors
            for i, v in enumerate(violations):
                if v.get("severity") == "critical":
                    vt.setStyle(TableStyle([('TEXTCOLOR', (2, i+1), (2, i+1), colors.red)]))
                elif v.get("severity") == "high":
                    vt.setStyle(TableStyle([('TEXTCOLOR', (2, i+1), (2, i+1), colors.orange)]))
            
            elements.append(vt)
        else:
            elements.append(Paragraph("No regulatory violations detected. Site is compliant.", styles['Normal']))
            
        report.build(elements)
    except Exception as e:
        print(f"PDF Build Error: {e}")
        
    return dxf_path, dwg_path, pdf_path
