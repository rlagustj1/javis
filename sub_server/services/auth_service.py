"""
ClassBoard - 인증 서비스
JWT 기반 로그인/회원가입 + RBAC 권한 관리
"""
import os
from datetime import datetime, timedelta
from typing import Optional
from pathlib import Path

import bcrypt
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

from db.database import get_db
from models.classboard_schemas import UserInfo

# .env 로드
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

# ── 설정 ──────────────────────────────────────────────────
JWT_SECRET = os.getenv("CLASSBOARD_JWT_SECRET", "classboard-default-secret-change-me")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24 * 7  # 7일

ADMIN_EMAILS = [
    e.strip()
    for e in os.getenv("CLASSBOARD_ADMIN_EMAILS", "").split(",")
    if e.strip()
]

# ── Bearer 토큰 ──────────────────────────────────────────
security = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    # bcrypt는 bytes를 필요로 함
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False



def create_access_token(user_id: int, role: str) -> str:
    expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRE_HOURS)
    payload = {"sub": str(user_id), "role": role, "exp": expire}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


# ── 회원가입 ──────────────────────────────────────────────
async def register(email: str, password: str, name: str) -> dict:
    db = await get_db()
    try:
        # 중복 체크
        cursor = await db.execute("SELECT id FROM cb_users WHERE email = ?", (email,))
        if await cursor.fetchone():
            raise HTTPException(status_code=400, detail="이미 가입된 이메일입니다.")

        # 관리자 이메일 체크
        role = "admin" if email in ADMIN_EMAILS else "student"

        hashed = hash_password(password)
        now = datetime.now().isoformat()

        cursor = await db.execute(
            "INSERT INTO cb_users (email, password_hash, name, role, created_at) VALUES (?, ?, ?, ?, ?)",
            (email, hashed, name, role, now),
        )
        await db.commit()

        user_id = cursor.lastrowid
        token = create_access_token(user_id, role)

        return {
            "access_token": token,
            "user": UserInfo(id=user_id, email=email, name=name, role=role),
        }
    finally:
        await db.close()


# ── 로그인 ────────────────────────────────────────────────
async def login(email: str, password: str) -> dict:
    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM cb_users WHERE email = ?", (email,))
        row = await cursor.fetchone()

        if not row or not verify_password(password, row["password_hash"]):
            raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")

        token = create_access_token(row["id"], row["role"])

        return {
            "access_token": token,
            "user": UserInfo(
                id=row["id"],
                email=row["email"],
                name=row["name"],
                role=row["role"],
            ),
        }
    finally:
        await db.close()


# ── 현재 사용자 가져오기 (Dependency) ─────────────────────
async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> Optional[UserInfo]:
    """토큰이 있으면 사용자 정보를 반환, 없으면 None"""
    if not credentials:
        return None

    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload.get("sub", 0))
        role = payload.get("role", "student")
    except JWTError:
        return None

    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM cb_users WHERE id = ?", (user_id,))
        row = await cursor.fetchone()
        if not row:
            return None
        return UserInfo(id=row["id"], email=row["email"], name=row["name"], role=row["role"])
    finally:
        await db.close()


async def require_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> UserInfo:
    """로그인 필수 Dependency"""
    if not credentials:
        raise HTTPException(status_code=401, detail="로그인이 필요합니다.")

    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload.get("sub", 0))
    except JWTError:
        raise HTTPException(status_code=401, detail="유효하지 않은 토큰입니다.")

    db = await get_db()
    try:
        cursor = await db.execute("SELECT * FROM cb_users WHERE id = ?", (user_id,))
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=401, detail="사용자를 찾을 수 없습니다.")
        return UserInfo(id=row["id"], email=row["email"], name=row["name"], role=row["role"])
    finally:
        await db.close()


async def require_admin(
    user: UserInfo = Depends(require_user),
) -> UserInfo:
    """관리자 권한 필수 Dependency"""
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="관리자 권한이 필요합니다.")
    return user
