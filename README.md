# Remove PDF Embedded Links

Script Python tự động xóa các link nhúng (hyperlinks) khỏi file PDF, giữ lại link trên các trang được chỉ định (mặc định: trang 13, 14, 15).

## 🚀 Hướng dẫn sử dụng

### 1. Cài đặt thư viện (nếu chưa cài)
```bash
pip install -r requirements.txt
```

### 2. Chạy script

- **Chạy tự động (tạo file `_cleaned.pdf`):**
  ```bash
  python3 remove_pdf_links.py
  ```

- **Ghi đè trực tiếp lên file gốc:**
  ```bash
  python3 remove_pdf_links.py --inplace
  ```

- **Tùy chỉnh file đầu vào / đầu ra / các trang cần giữ link:**
  ```bash
  python3 remove_pdf_links.py -i "ten_file.pdf" -o "ten_file_moi.pdf" -k "13,14,15"
  ```
