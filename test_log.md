# Nhật ký kiểm thử (Test Log) API

## 1. Đăng ký thành công
- **Endpoint:** `POST /api/register`
- **Body gửi lên:** `{"username": "nhanvien01", "password": "MậtKhẩuSiêuBảoMật"}`
- **Kết quả trả về (200 OK):**
```json
{
  "message": "Đăng ký thành công",
  "username": "nhanvien01"
}
```

## 2. Đăng nhập thành công nhận JWT
- **Endpoint:** `POST /api/login`
- **Body gửi lên:** `{"username": "nhanvien01", "password": "MậtKhẩuSiêuBảoMật"}`
- **Kết quả trả về (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

## 3. Gửi JWT để gọi API Profile thành công
- **Endpoint:** `GET /api/profile`
- **Header:** `Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`
- **Kết quả trả về (200 OK):**
```json
{
  "message": "Welcome, nhanvien01!"
}
```

## 4. Gửi sai mật khẩu (Test bảo mật)
- **Endpoint:** `POST /api/login`
- **Body gửi lên:** `{"username": "nhanvien01", "password": "SaiMatKhauRoi"}`
- **Kết quả trả về (401 Unauthorized):**
```json
{
  "detail": "Invalid username or password"
}
```
