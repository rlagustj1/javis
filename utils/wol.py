"""
Wake-on-LAN 유틸리티
서브컴이 꺼져 있을 때 Magic Packet을 전송하여 원격 부팅한다.
"""
import asyncio
import aiohttp
from wakeonlan import send_magic_packet


async def wake_and_wait(
    mac_address: str,
    server_url: str,
    max_retries: int = 15,
    retry_interval: float = 2.0,
) -> bool:
    """
    1. Magic Packet 전송
    2. 서버가 응답할 때까지 대기
    3. 성공 시 True, 실패 시 False 반환
    """
    # MAC 주소 형식 정리 (구분자 통일)
    mac = mac_address.replace("-", ":").upper()
    print(f"🔌 Wake-on-LAN 전송: {mac}")
    send_magic_packet(mac)

    # 서버 응답 대기
    status_url = f"{server_url.rstrip('/')}/status"
    for attempt in range(1, max_retries + 1):
        await asyncio.sleep(retry_interval)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(status_url, timeout=aiohttp.ClientTimeout(total=3)) as resp:
                    if resp.status == 200:
                        print(f"✅ 서브 서버 응답 확인 (시도 {attempt}/{max_retries})")
                        return True
        except Exception:
            print(f"⏳ 서브 서버 대기 중... ({attempt}/{max_retries})")

    print("❌ 서브 서버 응답 시간 초과")
    return False


async def check_server_alive(server_url: str, timeout: float = 3.0) -> bool:
    """서브 서버가 활성 상태인지 확인한다."""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{server_url.rstrip('/')}/status",
                timeout=aiohttp.ClientTimeout(total=timeout),
            ) as resp:
                return resp.status == 200
    except Exception:
        return False
