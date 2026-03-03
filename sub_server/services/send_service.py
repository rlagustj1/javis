"""
파일 전송 서비스
- Phase 1: 로컬 복사 방식
- Phase 4: 카카오톡 전송 확장 예정
"""
import shutil
from pathlib import Path
from config import STORAGE_ROOT, SEND_METHOD, SEND_TARGET_DIR


async def send_file(relative_path: str, target: str = "default") -> dict:
    """
    파일을 지정된 대상으로 전송한다.
    
    현재는 로컬 복사만 지원.
    향후 카카오톡 API / pyautogui 자동화로 확장.
    """
    source = (STORAGE_ROOT / relative_path).resolve()
    if not str(source).startswith(str(STORAGE_ROOT.resolve())):
        raise PermissionError(f"접근 불가: {relative_path}")
    if not source.exists():
        raise FileNotFoundError(f"파일 없음: {relative_path}")

    if SEND_METHOD == "local_copy":
        if not SEND_TARGET_DIR:
            return {
                "success": False,
                "message": "SEND_TARGET_DIR이 설정되지 않았습니다. .env 파일을 확인하세요.",
            }
        target_dir = Path(SEND_TARGET_DIR)
        target_dir.mkdir(parents=True, exist_ok=True)
        dest = target_dir / source.name
        shutil.copy2(str(source), str(dest))
        return {
            "success": True,
            "message": f"파일 복사 완료: {dest}",
        }
    elif SEND_METHOD == "kakao":
        # TODO: Phase 4에서 카카오톡 전송 구현
        return {
            "success": False,
            "message": "카카오톡 전송은 아직 구현되지 않았습니다.",
        }
    else:
        return {
            "success": False,
            "message": f"지원하지 않는 전송 방식: {SEND_METHOD}",
        }
