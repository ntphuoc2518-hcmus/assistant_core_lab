# Runbook — Study Assistant

Tài liệu hướng dẫn khởi động, kiểm tra, bảo toàn dữ liệu và rollback hệ thống Study Assistant (`api` + `ui`).

## 1. Prepare environment (`.env`)
Sao chép tệp cấu hình mẫu và điền các biến cục bộ (tuyệt đối không commit `.env` lên Git):
```bash
cp .env.example .env