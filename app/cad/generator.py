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
    
    # 1. Setup CAD Layers
    doc.layers.add("BOUNDARY", color=7)
    
    # 2. Draw Geometry in CAD
    if "chain_path" in geometry:
        chain_pts = [(pt["x"], pt["y"]) for pt in geometry["chain_path"]]
        if chain_pts:
            msp.add_lwpolyline(chain_pts, dxfattribs={"layer": "CHAIN"})
            
    if "pendant_boundary" in geometry:
        p_pts = [(pt["x"], pt["y"]) for pt in geometry["pendant_boundary"]]
        if p_pts:
            msp.add_lwpolyline(p_pts + [p_pts[0]], dxfattribs={"layer": "PENDANT", "color": 2})

    if "gems" in geometry:
        for i, gem in enumerate(geometry["gems"]):
            center = gem.get("center", {"x": 0, "y": 0})
            radius = gem.get("radius_mm", 3.0)
            msp.add_circle((center["x"], center["y"]), radius, dxfattribs={"layer": "GEMS", "color": 3})
    
    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    dxf_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}.dxf")
    pdf_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}.pdf")
    img_path = os.path.join(settings.OUTPUT_DIR, f"{site_id}_preview.png")
    
    doc.saveas(dxf_path)
    # Convert DXF -> DWG (uses ODA File Converter if available)
    dwg_path = _convert_dxf_to_dwg(dxf_path)
    
    # 3. Create Visualization Image for PDF
    try:
        fig, ax = plt.subplots(figsize=(8, 6))
        if "chain_path" in geometry:
            pts = [(pt["x"], pt["y"]) for pt in geometry["chain_path"]]
            if len(pts) >= 2:
                cx, cy = zip(*pts)
                ax.plot(cx, cy, 'k-', linewidth=2, label='Chain')
                
        if "pendant_boundary" in geometry:
            pts = [(pt["x"], pt["y"]) for pt in geometry["pendant_boundary"]]
            if len(pts) >= 3:
                bx, by = zip(*(pts + [pts[0]]))
                ax.plot(bx, by, 'b-', linewidth=1.5, label='Pendant')

        if "gems" in geometry:
            for i, gem in enumerate(geometry["gems"]):
                center = gem.get("center", {"x": 0, "y": 0})
                ax.plot(center["x"], center["y"], 'rD', markersize=6, label='Gem' if i == 0 else "")
        
        ax.set_aspect('equal')
        ax.legend()
        ax.set_title(f"Site Layout: {site_info.get('name', 'Unnamed')}")
        fig.savefig(img_path, dpi=150, bbox_inches='tight')
        plt.close(fig)
    except Exception as e:
        print(f"Viz Error: {e}")
        img_path = None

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
        
    return dwg_path, "", pdf_path
