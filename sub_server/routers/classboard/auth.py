"""
ClassBoard - 인증 라우터
POST /api/cb/register, POST /api/cb/login, GET /api/cb/me
"""
from fastapi import APIRouter, Depends
from models.classboard_schemas import (
    RegisterRequest, LoginRequest, TokenResponse, UserInfo,
)
from services.auth_service import register, login, require_user

router = APIRouter(prefix="/api/cb", tags=["ClassBoard Auth"])


@router.post("/register", response_model=TokenResponse)
async def api_register(req: RegisterRequest):
    """회원가입"""
    result = await register(req.email, req.password, req.name)
    return TokenResponse(
        access_token=result["access_token"],
        user=result["user"],
    )


@router.post("/login", response_model=TokenResponse)
async def api_login(req: LoginRequest):
    """로그인"""
    result = await login(req.email, req.password)
    return TokenResponse(
        access_token=result["access_token"],
        user=result["user"],
    )


@router.get("/me", response_model=UserInfo)
async def api_me(user: UserInfo = Depends(require_user)):
    """현재 로그인한 사용자 정보"""
    return user
