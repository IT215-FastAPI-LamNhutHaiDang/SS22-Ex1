import os
import time
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import bcrypt
import jwt
from dotenv import load_dotenv

# Tải cấu hình từ file .env vào chương trình
load_dotenv()

app = FastAPI()
# Công cụ security của FastAPI để tự động lấy token từ header "Authorization: Bearer <token>"
security = HTTPBearer()

# Lấy SECRET_KEY từ biến môi trường (nếu không có thì dùng mặc định)
SECRET_KEY = os.getenv("SECRET_KEY", "dev_secret_key_mac_dinh")
ALGORITHM = "HS256"

# Database giả lập (dùng dictionary) để lưu dữ liệu khi chưa dùng SQL
fake_db = {}

# Khai báo cấu trúc dữ liệu gửi lên
class UserRequest(BaseModel):
    username: str
    password: str

# ----------------------------------------------------
# PHẦN 1: ĐĂNG KÝ TÀI KHOẢN
# ----------------------------------------------------
@app.post("/api/register")
def register(user: UserRequest):
    # Kiểm tra xem user đã tồn tại chưa
    if user.username in fake_db:
        raise HTTPException(status_code=400, detail="Tên đăng nhập đã tồn tại")
    
    # Tạo muối (salt) và băm mật khẩu bằng thư viện bcrypt
    salt = bcrypt.gensalt()
    # Chuyển password thành byte trước khi băm
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), salt)
    
    # Lưu vào database giả
    fake_db[user.username] = {
        "username": user.username,
        "hashed_password": hashed_password
    }
    
    return {"message": "Đăng ký thành công", "username": user.username}

# ----------------------------------------------------
# PHẦN 2 & 3: ĐĂNG NHẬP & CẤP PHÁT JWT
# ----------------------------------------------------
@app.post("/api/login")
def login(user: UserRequest):
    # Tìm user trong database
    db_user = fake_db.get(user.username)
    
    # Nếu không thấy user HOẶC hàm checkpw trả về False (sai pass)
    # Cố tình gộp chung thông báo lỗi để tránh bị dò tài khoản
    if not db_user or not bcrypt.checkpw(user.password.encode('utf-8'), db_user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password" # Lỗi chung chung
        )
    
    # ------------- Phần 3: Tạo JWT -------------
    # Lấy thời gian hiện tại (dạng giây Unix Timestamp)
    current_time = int(time.time())
    # Hạn sử dụng: hiện tại + 30 phút (1800 giây)
    expire_time = current_time + (30 * 60) 
    
    # Tạo Payload chứa các Claims bắt buộc
    payload = {
        "sub": user.username,   # Ai đang sở hữu token này
        "iat": current_time,    # Ngày giờ cấp
        "exp": expire_time      # Ngày giờ hết hạn
    }
    
    # Ký token với Header, Payload và Signature tự động
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    return {
        "access_token": token,
        "token_type": "bearer"
    }

# ----------------------------------------------------
# PHẦN 4: API THỬ NGHIỆM (PROTECTED ROUTE)
# ----------------------------------------------------
@app.get("/api/profile")
def get_profile(credentials: HTTPAuthorizationCredentials = Depends(security)):
    # Biến credentials.credentials chứa chuỗi token client gửi lên
    token = credentials.credentials
    
    try:
        # Giải mã và xác thực token. Hàm decode sẽ tự động check chữ ký và thời hạn (exp)
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Nếu giải mã thành công, lấy ra username từ claim "sub"
        username = payload.get("sub")
        return {"message": f"Welcome, {username}!"}
        
    # Bắt lỗi khi Token đã hết hạn 30 phút
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token đã hết hạn, vui lòng đăng nhập lại"
        )
    # Bắt lỗi khi Token bị sửa đổi bậy bạ hoặc sai chữ ký
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ hoặc đã bị thay đổi"
        )
