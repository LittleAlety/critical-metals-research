#!/usr/bin/env python3
"""Vector-marker digitization of Mowafy & Mohamed (2014), printed p.22.
Requires PyMuPDF, NumPy, pandas. Does not recover replicate-level raw data.
"""
from __future__ import annotations
import argparse, json, math
from pathlib import Path
import fitz
import numpy as np
import pandas as pd

FIGS = {
    "La": {"figure":"Fig.5","plot":(76.0,297.0,271.0,455.0),"legend":(190.0,392.0,260.0,430.0),
           "x_ticks_px":[76.922,146.902,269.806],"x_ticks_value":[0.04,0.1,0.5],
           "y_ticks_px":[451.450,396.063,340.725],"y_ticks_value":[0.1,1.0,10.0],"metal":"La(III)"},
    "Nd": {"figure":"Fig.6","plot":(342.0,71.0,540.0,232.0),"legend":(449.0,165.0,509.0,203.0),
           "x_ticks_px":[342.751,413.812,538.550],"x_ticks_value":[0.04,0.1,0.5],
           "y_ticks_px":[231.028,177.821,122.027],"y_ticks_value":[0.1,1.0,10.0],"metal":"Nd(III)"},
    "Eu": {"figure":"Fig.7","plot":(342.0,310.0,540.0,465.0),"legend":(472.0,420.0,534.0,456.0),
           "x_ticks_px":[343.001,414.136,539.044],"x_ticks_value":[0.04,0.1,0.5],
           "y_ticks_px":[463.954,400.826,334.666],"y_ticks_value":[0.1,1.0,10.0],"metal":"Eu(III)"},
}
SHAPE_TO_ACID={"re":("square",1.0),"c":("circle",3.0),"l":("triangle",5.0)}
TABLE2={"La":{1.0:3.75,3.0:3.56,5.0:3.34},"Nd":{1.0:3.90,3.0:3.63,5.0:3.20},"Eu":{1.0:3.80,3.0:3.60,5.0:3.30}}

def inside(box,x,y):
    x0,y0,x1,y1=box
    return x0<=x<=x1 and y0<=y<=y1

def unique_markers(page,cfg):
    x0,y0,x1,y1=cfg["plot"]; lx0,ly0,lx1,ly1=cfg["legend"]
    found={k:[] for k in SHAPE_TO_ACID}
    for d in page.get_drawings():
        r=d["rect"]; cx=(r.x0+r.x1)/2; cy=(r.y0+r.y1)/2
        if not inside((x0,y0,x1,y1),cx,cy) or inside((lx0,ly0,lx1,ly1),cx,cy): continue
        if not (2.4<=r.width<=5.5 and 2.4<=r.height<=5.5): continue
        kinds=set(item[0] for item in d["items"])
        shape=next((s for s in SHAPE_TO_ACID if s in kinds),None)
        if shape and not any(math.hypot(cx-x,cy-y)<0.15 for x,y in found[shape]): found[shape].append((cx,cy))
    for shape in found: found[shape].sort()
    return found

def log_calibration(px,values):
    a,b=np.polyfit(np.asarray(px,float),np.log10(np.asarray(values,float)),1)
    return float(a),float(b)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("pdf",type=Path); ap.add_argument("--outdir",type=Path,default=Path("mowafy2014_digitized")); args=ap.parse_args()
    args.outdir.mkdir(parents=True,exist_ok=True); doc=fitz.open(args.pdf)
    if len(doc)!=7: raise SystemExit(f"Expected 7-page PDF, got {len(doc)}")
    page=doc[4]; rows=[]; summary={}
    for key,cfg in FIGS.items():
        markers=unique_markers(page,cfg)
        ax,bx=log_calibration(cfg["x_ticks_px"],cfg["x_ticks_value"]); ay,by=log_calibration(cfg["y_ticks_px"],cfg["y_ticks_value"])
        summary[key]={"figure":cfg["figure"],"metal":cfg["metal"],"series":{},"marker_counts":{}}
        for shape,(marker,acid) in SHAPE_TO_ACID.items():
            pts=markers[shape]
            if not pts: continue
            xs=[]; ys=[]
            for j,(px,py) in enumerate(pts,1):
                conc=10**(ax*px+bx); D=10**(ay*py+by); xs.append(conc); ys.append(D)
                rows.append({"source_doi":"10.1016/j.seppur.2014.03.005","year":2014,"printed_page":22,"figure":cfg["figure"],"metal":cfg["metal"],
                    "acid_HNO3_M":acid,"marker":marker,"point_order_x":j,"x_pixel_pdf_pt":round(px,4),"y_pixel_pdf_pt":round(py,4),
                    "TDDGA_axis_value_M_digitized":round(conc,6),"D_digitized":round(D,6),
                    "digitization_status":"PDF_VECTOR_MARKER_CENTER_APPROXIMATE","uncertainty":"No replicate-level uncertainty; axis/marker digitization only"})
            if len(xs)>=2:
                slope,intercept=np.polyfit(np.log10(xs),np.log10(ys),1); reported=TABLE2[key][acid]
                summary[key]["series"][str(int(acid))]={"n_points":len(xs),"digitized_slope":round(float(slope),4),
                    "table2_reported_slope":reported,"digitized_minus_table2":round(float(slope-reported),4),
                    "digitized_intercept":round(float(intercept),4),"concentration_range_M":[round(float(min(xs)),4),round(float(max(xs)),4)]}
            summary[key]["marker_counts"][marker]=len(pts)
    pd.DataFrame(rows).to_csv(args.outdir/"mowafy2014_fig5_7_digitized_points.csv",index=False)
    table_rows=[]
    for metal,vals in TABLE2.items():
        for acid,slope in vals.items():
            table_rows.append({"source_doi":"10.1016/j.seppur.2014.03.005","year":2014,"printed_page":22,"table":"Table 2","metal":metal,"acid_HNO3_M":acid,
                "reported_slope_dlogD_dlogTDDGA":slope,"interpretation":"At 1 M only, authors state activity coefficient approximately unity and neglect aggregation so slope may be treated as stoichiometric number; 3/5 M remain apparent slopes"})
    pd.DataFrame(table_rows).to_csv(args.outdir/"mowafy2014_table2_slopes.csv",index=False)
    (args.outdir/"mowafy2014_digitization_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps({"point_count":len(rows),"summary":summary},indent=2))

if __name__=="__main__": main()
