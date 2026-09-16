#!/usr/bin/env python3
"""
Script to remove embedded hyperlinks from PDF files while keeping links on specified pages (default: pages 13, 14, 15).
"""

import os
import sys
import argparse
import subprocess

def ensure_dependencies():
    """Ensure PyMuPDF (fitz) is installed; attempt auto-installation if missing."""
    try:
        import fitz
    except ImportError:
        print("[*] PyMuPDF (fitz) is not installed. Installing pymupdf...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pymupdf"])
            import fitz
        except Exception as e:
            print(f"[!] Failed to auto-install pymupdf: {e}")
            print("Please run: pip install pymupdf")
            sys.exit(1)
    return fitz

def parse_page_list(page_str: str) -> set:
    """Parse comma-separated page numbers/ranges (e.g., '13,14,15' or '13-15')."""
    pages = set()
    for part in page_str.split(','):
        part = part.strip()
        if not part:
            continue
        if '-' in part:
            start, end = part.split('-', 1)
            pages.update(range(int(start.strip()), int(end.strip()) + 1))
        else:
            pages.add(int(part))
    return pages

def remove_pdf_links(input_pdf: str, output_pdf: str, keep_pages: set):
    """
    Remove hyperlinks from all pages except those in keep_pages (1-indexed).
    """
    fitz = ensure_dependencies()
    
    if not os.path.exists(input_pdf):
        print(f"[!] File not found: {input_pdf}")
        sys.exit(1)

    print(f"\n=======================================================")
    print(f"[*] Processing: {input_pdf}")
    print(f"[*] Pages to preserve links: {sorted(list(keep_pages))}")
    print(f"=======================================================")

    doc = fitz.open(input_pdf)
    total_pages = len(doc)
    print(f"[*] Total pages: {total_pages}\n")

    total_removed = 0
    total_kept = 0

    for page_idx in range(total_pages):
        page_num = page_idx + 1  # 1-indexed
        page = doc[page_idx]
        links = page.get_links()

        if not links:
            continue

        if page_num in keep_pages:
            print(f"[PRESERVED] Page {page_num}: Keeping {len(links)} link(s)")
            for link in links:
                uri = link.get('uri', link.get('page', 'Internal link'))
                print(f"   -> Link: {uri}")
            total_kept += len(links)
        else:
            print(f"[REMOVED]   Page {page_num}: Removing {len(links)} link(s)")
            for link in links:
                uri = link.get('uri', link.get('page', 'Internal link'))
                print(f"   -> Removed link: {uri}")
                page.delete_link(link)
                total_removed += 1

    print(f"\n=======================================================")
    print(f"[*] Summary:")
    print(f"    - Links removed:   {total_removed}")
    print(f"    - Links preserved: {total_kept}")
    print(f"=======================================================")

    # Save output PDF
    doc.save(output_pdf, garbage=3, deflate=True)
    doc.close()
    
    file_size_mb = os.path.getsize(output_pdf) / (1024 * 1024)
    print(f"[✓] Successfully saved cleaned PDF to: {output_pdf} ({file_size_mb:.2f} MB)\n")

def find_default_pdf() -> str:
    """Find the first PDF file in the current working directory."""
    files = [f for f in os.listdir('.') if f.lower().endswith('.pdf') and not f.endswith('_cleaned.pdf')]
    if files:
        # Prefer the original PDF
        for f in files:
            if '20.10' in f:
                return f
        return files[0]
    return None

def main():
    parser = argparse.ArgumentParser(description="Remove PDF embedded links while preserving links on specific pages.")
    parser.add_argument("-i", "--input", help="Path to input PDF file (auto-detected if not specified)")
    parser.add_argument("-o", "--output", help="Path to output PDF file (default: [input]_cleaned.pdf)")
    parser.add_argument("-k", "--keep", default="13,14,15", help="Comma-separated page numbers to keep links on (1-indexed, default: 13,14,15)")
    parser.add_argument("--inplace", action="store_true", help="Overwrite the input PDF file directly")

    args = parser.parse_args()

    input_pdf = args.input
    if not input_pdf:
        input_pdf = find_default_pdf()
        if not input_pdf:
            print("[!] No PDF file found in current directory. Please specify with -i <filename.pdf>")
            sys.exit(1)

    keep_pages = parse_page_list(args.keep)

    if args.inplace:
        temp_output = input_pdf + ".tmp.pdf"
        remove_pdf_links(input_pdf, temp_output, keep_pages)
        os.replace(temp_output, input_pdf)
        print(f"[✓] Overwritten original file: {input_pdf}")
    else:
        output_pdf = args.output
        if not output_pdf:
            base, ext = os.path.splitext(input_pdf)
            output_pdf = f"{base}_cleaned{ext}"
        remove_pdf_links(input_pdf, output_pdf, keep_pages)

if __name__ == "__main__":
    main()
