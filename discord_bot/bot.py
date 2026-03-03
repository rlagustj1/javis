"""
JAVIS Discord Bot
사용자 요청 수신 → LLM 호출 → Tool 실행 → 응답 반환
"""
import os
import sys
import asyncio
from pathlib import Path
import discord
from discord.ext import commands
from dotenv import load_dotenv

# 경로 설정
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
load_dotenv(ROOT_DIR / ".env")

from discord_bot.llm_client import LLMClient
from discord_bot.tool_router import ToolRouter
from discord_bot.reminder import ReminderService
from discord_bot.dashboard import DashboardService
from utils.wol import check_server_alive, wake_and_wait

# ── 환경 변수 ──────────────────────────────────────────────
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")
SUB_SERVER_URL = os.getenv("SUB_SERVER_URL", "http://localhost:8000")
SUB_MAC_ADDRESS = os.getenv("SUB_MAC_ADDRESS", "")
LLM_SERVER_URL = os.getenv("LLM_SERVER_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL") or "gemma3:4b"
# 리마인드 채널 파싱 (콤마로 구분된 여러 ID 지원)
REMINDER_CHANNELS_RAW = os.getenv("REMINDER_CHANNEL_ID", "0")
REMINDER_CHANNEL_IDS = [
    int(cid.strip()) for cid in REMINDER_CHANNELS_RAW.split(",") 
    if cid.strip().isdigit() and int(cid.strip()) > 0
]
REMINDER_INTERVAL = int(os.getenv("REMINDER_INTERVAL", "3600"))
D_DAY_VIEW_CHANNEL_ID = int(os.getenv("D_DAY_VIEW_CHANNEL_ID") or "0")
CALENDAR_VIEW_CHANNEL_ID = int(os.getenv("CALENDAR_VIEW_CHANNEL_ID") or "0")

# ── Bot 설정 ───────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
llm_client = LLMClient(server_url=LLM_SERVER_URL, model=LLM_MODEL)
tool_router = ToolRouter(sub_server_url=SUB_SERVER_URL)
reminder_service = ReminderService(
    sub_server_url=SUB_SERVER_URL,
    channel_ids=REMINDER_CHANNEL_IDS,
    check_interval=REMINDER_INTERVAL,
)
dashboard_service = DashboardService(
    sub_server_url=SUB_SERVER_URL,
    d_day_channel_id=D_DAY_VIEW_CHANNEL_ID,
    cal_channel_id=CALENDAR_VIEW_CHANNEL_ID,
    update_interval=600  # 10분마다 업데이트
)


@bot.event
async def on_ready():
    """봇이 준비되면 호출된다."""
    print(f"✅ JAVIS Bot 온라인: {bot.user}")
    print(f"📡 서브 서버: {SUB_SERVER_URL}")
    print(f"🧠 LLM 서버: {LLM_SERVER_URL} (모델: {LLM_MODEL})")

    # 리마인드 서비스 시작
    if REMINDER_CHANNEL_IDS:
        bot.loop.create_task(reminder_service.start(bot))
    
    # 대시보드 서비스 시작
    if D_DAY_VIEW_CHANNEL_ID or CALENDAR_VIEW_CHANNEL_ID:
        bot.loop.create_task(dashboard_service.start(bot))


@bot.event
async def on_message(message: discord.Message):
    """메시지를 수신하면 처리한다."""
    # 봇 자신의 메시지는 무시
    if message.author == bot.user:
        return

    # 명령어 처리
    await bot.process_commands(message)

    # 명령어가 아닌 경우 LLM 처리
    if message.content.startswith("!"):
        return

    # DM 또는 봇이 멘션된 경우에만 응답
    is_dm = isinstance(message.channel, discord.DMChannel)
    is_mentioned = bot.user in message.mentions
    if not is_dm and not is_mentioned:
        return

    # 멘션 제거
    user_input = message.content.replace(f"<@{bot.user.id}>", "").strip()
    if not user_input:
        return

    async with message.channel.typing():
        # 1. 서브 서버 상태 확인 (Tool 호출이 필요할 수 있으므로)
        sub_alive = await check_server_alive(SUB_SERVER_URL)
        if not sub_alive and SUB_MAC_ADDRESS:
            await message.reply("🔌 서브 서버가 꺼져 있습니다. WOL로 부팅 중...")
            woke = await wake_and_wait(SUB_MAC_ADDRESS, SUB_SERVER_URL)
            if not woke:
                await message.reply("⚠️ 서브 서버를 깨울 수 없습니다. 수동으로 확인해주세요.")
                return

        # 2. LLM에 메시지 전달
        llm_response = await llm_client.generate(user_input)

        # 3. Tool action 확인 및 실행
        tool_result = await tool_router.process_llm_response(llm_response)

        if tool_result:
            # Tool이 실행됨 → 결과를 LLM에 전달하여 최종 응답 생성
            final_response = await llm_client.generate(
                user_message=user_input,
                tool_result=tool_result,
            )
            await send_long_message(message.channel, final_response)
            
            # 일정 추가(add_schedule)가 성공했다면 대시보드 강제 새로고침
            if tool_result.get("action") == "add_schedule" and tool_result.get("result", {}).get("success"):
                await dashboard_service.refresh_once(bot)
        else:
            # Tool 없음 → LLM 응답 직접 전달
            await send_long_message(message.channel, llm_response)


async def send_long_message(channel, text: str, max_length: int = 2000):
    """Discord 메시지 길이 제한(2000자)을 고려하여 분할 전송한다."""
    if not text:
        text = "✅ 처리 완료"

    while len(text) > max_length:
        # 줄바꿈 위치에서 분할
        split_at = text.rfind("\n", 0, max_length)
        if split_at == -1:
            split_at = max_length
        await channel.send(text[:split_at])
        text = text[split_at:].lstrip("\n")

    if text:
        await channel.send(text)


# ── 명령어들 ───────────────────────────────────────────────
@bot.command(name="상태")
async def cmd_status(ctx: commands.Context):
    """서브 서버 상태를 확인한다."""
    alive = await check_server_alive(SUB_SERVER_URL)
    if alive:
        result = await tool_router.execute({"action": "status", "parameters": {}})
        if result["success"]:
            data = result["data"]
            embed = discord.Embed(title="📊 서브 서버 상태", color=0x2ECC71)
            embed.add_field(name="상태", value=data.get("status", "?"), inline=True)
            embed.add_field(name="업타임", value=f"{data.get('uptime_seconds', 0):.0f}초", inline=True)
            embed.add_field(name="디스크", value=f"{data.get('disk_free_gb', 0):.1f}GB 남음", inline=True)
            await ctx.send(embed=embed)
        else:
            await ctx.send("⚠️ 서버 상태 조회 실패")
    else:
        await ctx.send("🔴 서브 서버 오프라인")


@bot.command(name="일정")
async def cmd_schedule(ctx: commands.Context):
    """일정 목록을 조회한다."""
    result = await tool_router.execute({"action": "get_schedule", "parameters": {}})
    if result["success"] and result["data"]:
        schedules = result["data"].get("schedules", [])
        if not schedules:
            await ctx.send("📅 등록된 일정이 없습니다.")
            return

        embed = discord.Embed(title="📅 일정 목록", color=0x3498DB)
        for s in schedules[:10]:  # 최대 10개
            d_day = s.get("d_day", 0)
            if d_day < 0:
                status = "⏰ 지남"
            elif d_day == 0:
                status = "🚨 오늘!"
            elif d_day <= 3:
                status = f"⚠️ D-{d_day}"
            else:
                status = f"📅 D-{d_day}"
            embed.add_field(
                name=f"{status} {s['title']}",
                value=f"마감: {s['due_date']}",
                inline=False,
            )
        await ctx.send(embed=embed)
    else:
        await ctx.send("⚠️ 일정 조회 실패")


@bot.command(name="요약")
async def cmd_summarize(ctx: commands.Context, *, text: str = ""):
    """텍스트를 요약한다."""
    if not text:
        await ctx.send("📝 요약할 텍스트를 입력해주세요. 예: `!요약 수업 내용...`")
        return

    async with ctx.typing():
        response = await llm_client.summarize(text)

        # Tool action 확인 (일정 감지 시 자동 추가)
        tool_result = await tool_router.process_llm_response(response)
        if tool_result:
            final = await llm_client.generate(
                user_message=f"요약 요청: {text}",
                tool_result=tool_result,
            )
            await send_long_message(ctx.channel, final)
        else:
            await send_long_message(ctx.channel, response)


@bot.command(name="새로고침")
async def cmd_refresh(ctx: commands.Context):
    """대시보드를 즉시 새로고침한다."""
    async with ctx.typing():
        await dashboard_service.refresh_once(bot)
        await ctx.send("🔄 대시보드(D-day 및 캘린더)를 새로고침했습니다.")


@bot.command(name="검색")
async def cmd_search(ctx: commands.Context, *, query: str = ""):
    """웹 검색을 수행한다."""
    if not query:
        await ctx.send("🔍 검색어를 입력해주세요. 예: `!검색 파이썬 FastAPI 튜토리얼`")
        return

    async with ctx.typing():
        result = await tool_router.execute({
            "action": "web_search",
            "parameters": {"query": query, "max_results": 5},
        })
        if result["success"] and result["data"]:
            results = result["data"].get("results", [])
            if not results:
                await ctx.send("검색 결과가 없습니다.")
                return

            embed = discord.Embed(title=f"🔍 검색: {query}", color=0x9B59B6)
            for r in results[:5]:
                embed.add_field(
                    name=r.get("title", "제목 없음"),
                    value=f"{r.get('snippet', '')[:100]}\n[링크]({r.get('url', '')})",
                    inline=False,
                )
            await ctx.send(embed=embed)
        else:
            await ctx.send("⚠️ 검색 실패")


# ── 실행 ───────────────────────────────────────────────────
def main():
    if not DISCORD_TOKEN or DISCORD_TOKEN == "your_discord_bot_token_here":
        print("❌ DISCORD_TOKEN이 설정되지 않았습니다.")
        print("   .env 파일에 DISCORD_TOKEN을 설정하세요.")
        sys.exit(1)

    print("🚀 JAVIS Bot 시작...")
    bot.run(DISCORD_TOKEN)


if __name__ == "__main__":
    main()
