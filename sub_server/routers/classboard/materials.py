"""
ClassBoard - 자료실 라우터
"""
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from models.classboard_schemas import MaterialResponse, MaterialListResponse, UserInfo
from services.material_service import save_material, get_materials, get_material_path, delete_material
from services.auth_service import require_admin, require_user

router = APIRouter(prefix="/api/cb/materials", tags=["ClassBoard Materials"])


@router.post("/upload", response_model=MaterialResponse)
async def api_upload_material(
    file: UploadFile = File(...),
    subject: str = Form("기타"),
    user: UserInfo = Depends(require_admin),
):
    """자료 업로드 (관리자 전용)"""
    try:
        file_bytes = await file.read()
        return await save_material(subject, file.filename, file_bytes, user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=MaterialListResponse)
async def api_get_materials(subject: str | None = Query(None, description="과목 필터")):
    """자료 목록 조회 (로그인 불필요)"""
    materials = await get_materials(subject)
    return MaterialListResponse(materials=materials)


@router.get("/{material_id}/download")
async def api_download_material(material_id: int):
    """자료 다운로드 (로그인 불필요)"""
    path = await get_material_path(material_id)
    if not path:
        raise HTTPException(status_code=404, detail="자료를 찾을 수 없습니다.")
    return FileResponse(
        path=str(path),
        filename=path.name,
        media_type="application/octet-stream",
    )


@router.delete("/{material_id}")
async def api_delete_material(material_id: int, user: UserInfo = Depends(require_admin)):
    """자료 삭제 (관리자 전용)"""
    deleted = await delete_material(material_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="자료를 찾을 수 없습니다.")
    return {"success": True, "message": "자료가 삭제되었습니다."}
