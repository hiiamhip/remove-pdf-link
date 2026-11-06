#!/usr/bin/env python3
"""
Script to remove embedded hyperlinks from PDF files:
Loops through each page, skips pages without hyperlinks, removes full-page hyperlinks,
and preserves hyperlinks wrapping text.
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

def is_full_page_link(link_rect, page_rect, area_threshold: float = 0.5) -> bool:
    """
    Xác định xem hyperlink có phải là hyperlink toàn trang (hoặc bao phủ phần lớn trang) hay không.
    - True nếu rect bằng đúng page.rect
    - True nếu diện tích link chiếm >= area_threshold (mặc định 50%) diện tích trang.
    """
    if link_rect == page_rect:
        return True
    page_area = abs(page_rect)
    if page_area <= 0:
        return False
    intersection = link_rect & page_rect
    return (abs(intersection) / page_area) >= area_threshold

def remove_fullpage_links(input_pdf: str, output_pdf: str = None) -> str:
    """
    Lặp qua từng trang của file PDF:
    - Nếu không có hyperlink thì next (continue).
    - Nếu có thì xóa hyperlink toàn trang, chỉ giữ lại hyperlink bọc vào text.
    """
    fitz = ensure_dependencies()

    if not os.path.exists(input_pdf):
        print(f"[!] File not found: {input_pdf}")
        sys.exit(1)

    if not output_pdf:
        base, ext = os.path.splitext(input_pdf)
        output_pdf = f"{base}_cleaned{ext}"

    print(f"\n=======================================================")
    print(f"[*] Đang xử lý: {input_pdf}")
    print(f"[*] Chế độ: Xóa link toàn trang, chỉ giữ lại link bọc text")
    print(f"=======================================================")

    doc = fitz.open(input_pdf)
    total_pages = len(doc)
    print(f"[*] Tổng số trang: {total_pages}\n")

    total_removed = 0
    total_kept = 0

    for page_idx, page in enumerate(doc):
        page_num = page_idx + 1
        links = page.get_links()

        # 1. Nếu không có hyperlink thì next sang trang tiếp theo
        if not links:
            continue

        print(f"[*] Trang {page_num}: Có {len(links)} hyperlink.")

        for link in links:
            rect = link.get("from", link.get("rect"))
            uri = link.get("uri", link.get("page", "Internal link"))

            # 2. Kiểm tra nếu là hyperlink toàn trang
            if is_full_page_link(rect, page.rect):
                print(f"    [-] [XÓA] Link toàn trang: {uri}")
                page.delete_link(link)
                total_removed += 1
            else:
                # 3. Giữ lại hyperlink bọc vào text
                text_inside = page.get_text("text", clip=rect).strip()
                print(f"    [+] [GIỮ] Link text: {uri} (text: '{text_inside}')")
                total_kept += 1

    print(f"\n=======================================================")
    print(f"[*] Kết quả:")
    print(f"    - Link toàn trang đã xóa: {total_removed}")
    print(f"    - Link text đã giữ lại:  {total_kept}")
    print(f"=======================================================")

    # Lưu lại file kết quả
    doc.save(output_pdf, garbage=3, deflate=True)
    doc.close()

    file_size_mb = os.path.getsize(output_pdf) / (1024 * 1024)
    print(f"[✓] Đã lưu file đã làm sạch tại: {output_pdf} ({file_size_mb:.2f} MB)\n")
    return output_pdf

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

def find_default_pdf() -> str:
    """Find the first PDF file in the current working directory."""
    files = [
        f for f in os.listdir('.') 
        if f.lower().endswith('.pdf') 
        and not f.endswith('_cleaned.pdf') 
        and not f.endswith('.tmp.pdf')
    ]
    if files:
        return files[0]
    return None

def main():
    parser = argparse.ArgumentParser(
        description="Xóa hyperlink toàn trang trong file PDF, chỉ giữ lại hyperlink bọc vào text."
    )
    parser.add_argument("-i", "--input", help="Đường dẫn file PDF đầu vào (tự động nhận diện nếu không truyền)")
    parser.add_argument("-o", "--output", help="Đường dẫn file PDF đầu ra (mặc định: [tên_file]_cleaned.pdf)")
    parser.add_argument("--inplace", action="store_true", help="Ghi đè trực tiếp lên file gốc")
    parser.add_argument("-k", "--keep", help="Tùy chọn nâng cao: Chỉ định trang cần giữ toàn bộ link (ví dụ: '13,14,15')")

    args = parser.parse_args()

    input_pdf = args.input
    if not input_pdf:
        input_pdf = find_default_pdf()
        if not input_pdf:
            print("[!] Không tìm thấy file PDF nào trong thư mục hiện tại. Hãy chỉ định bằng -i <ten_file.pdf>")
            sys.exit(1)

    if args.inplace:
        temp_output = input_pdf + ".tmp.pdf"
        remove_fullpage_links(input_pdf, temp_output)
        os.replace(temp_output, input_pdf)
        print(f"[✓] Đã ghi đè lên file gốc: {input_pdf}")
    else:
        output_pdf = args.output
        if not output_pdf:
            base, ext = os.path.splitext(input_pdf)
            output_pdf = f"{base}_cleaned{ext}"
        remove_fullpage_links(input_pdf, output_pdf)

if __name__ == "__main__":
    main()

