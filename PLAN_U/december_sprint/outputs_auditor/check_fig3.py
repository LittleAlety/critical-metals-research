#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Check if Gergoric Fig.3 is vector or raster"""
import sys
import os

# Try PyMuPDF
try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

PDF_PATH = r"F:\偷偷做点东西\scihub\chalmers520335_TODGA_SF.pdf"

def main():
    if not HAS_FITZ:
        print("PyMuPDF not available")
        return
    
    doc = fitz.open(PDF_PATH)
    print(f"Total pages: {len(doc)}")
    
    # Search all pages for "Fig. 3"
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        if "Fig. 3" in text or "Figure 3" in text:
            print(f"\n=== Page {page_num + 1} ===")
            print(f"Text snippet: {text[:300]}")
            print(f"  Drawings: {len(page.get_drawings())}")
            print(f"  Images: {len(page.get_images(full=True))}")
            
            # Save full text
            out_path = f"F:/偷偷做点东西/Critical-Metals-Research-v0.2/PLAN_U/december_sprint/outputs_auditor/page_{page_num+1}_text.txt"
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"  Saved text to {out_path}")
    
    # Also list all pages with drawing/image counts
    print("\n=== All pages summary ===")
    for page_num in range(len(doc)):
        page = doc[page_num]
        print(f"  Page {page_num + 1}: drawings={len(page.get_drawings())}, images={len(page.get_images(full=True))}")
    
    doc.close()

if __name__ == "__main__":
    main()
