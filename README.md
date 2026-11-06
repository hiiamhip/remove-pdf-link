# Remove PDF Embedded Links

Script Python tự động quét từng trang file PDF:
- Bỏ qua trang không có hyperlink (`next`).
- Xóa các hyperlink phủ toàn trang (full-page link do Canva/Figma/PowerPoint tạo ra khi gắn link vào slide/nền).
- Chỉ giữ lại các hyperlink được bọc chính xác vào text (REF, link tham khảo,...).

## 🚀 Hướng dẫn sử dụng

### 1. Cài đặt thư viện
```bash
pip install -r requirements.txt
```

### 2. Chạy script

- **Chạy tự động (tự tìm file PDF và tạo file `_cleaned.pdf`):**
  ```bash
  python3 remove_pdf_links.py
  ```

- **Ghi đè trực tiếp lên file gốc:**
  ```bash
  python3 remove_pdf_links.py --inplace
  ```

- **Chỉ định file đầu vào / đầu ra:**
  ```bash
  python3 remove_pdf_links.py -i "Content Plan - Xmas Box .pdf" -o "output.pdf"
  ```

