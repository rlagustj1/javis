"""
Distributed AI Assistant - JAVIS Dashboard Service
- D-day 순 정렬 뷰
- 월별 캘린더 뷰 (그리드 방식)
"""
import asyncio
import aiohttp
import calendar
import discord
from datetime import datetime, date


class DashboardService:
    """대시보드 채널의 메시지를 주기적으로 수정하여 최신 정보를 유지한다."""

    def __init__(self, sub_server_url: str, d_day_channel_id: int = 0, cal_channel_id: int = 0, update_interval: int = 600):
        self.sub_server_url = sub_server_url.rstrip("/")
        self.d_day_channel_id = d_day_channel_id
        self.cal_channel_id = cal_channel_id
        self.update_interval = update_interval

    async def fetch_schedules(self) -> list[dict]:
        """서브 서버에서 일정 목록을 가져온다."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.sub_server_url}/get_schedule", timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("schedules", [])
        except Exception as e:
            print(f"대시보드 데이터 조회 오류: {e}")
        return []

    def get_calendar_view(self, schedules: list[dict]) -> str:
        """현재 월의 텍스트 캘린더 뷰를 생성한다."""
        now = datetime.now()
        year, month = now.year, now.month
        cal = calendar.monthcalendar(year, month)
        
        # 유연한 날짜 체크 (2026-03-05, 2026-3-5 등 모든 형식 대응)
        scheduled_days = set()
        for s in schedules:
            try:
                # due_date가 'YYYY-MM-DD' 형식이 아닐 수도 있으므로 방어적으로 처리
                d_str = s["due_date"].split(" ")[0] # 시간 정보가 붙어있을 경우 제거
                parts = d_str.split("-")
                if len(parts) >= 3:
                    s_year = int(parts[0])
                    s_month = int(parts[1])
                    s_day = int(parts[2])
                    if s_year == year and s_month == month:
                        scheduled_days.add(s_day)
            except (ValueError, IndexError):
                continue

        header = f"📅 **{year}년 {month}월 일정표**\n"
        grid = "```\n"
        grid += " 일  월  화  수  목  금  토 \n"
        grid += "--------------------------\n"

        for week in cal:
            line = ""
            for day in week:
                if day == 0:
                    line += "    " # 빈 칸 4칸
                else:
                    if day in scheduled_days:
                        # 일정이 있는 날짜는 대괄호로 강조 [ 3] (4칸)
                        line += f"[{day:2d}]"
                    else:
                        # 일반 날짜는 공백으로 채움  3  (4칸)
                        line += f" {day:2d} "
            grid += line + "\n"
        
        grid += "```"
        return header + grid + "\n*`[ ]` 표시가 있는 날짜에 일정이 등록되어 있습니다.*"

    def get_dday_view(self, schedules: list[dict]) -> discord.Embed:
        """D-day 임박순 임베드 생성."""
        embed = discord.Embed(
            title="⏳ 임박한 일정 (D-day 순)",
            color=0x3498DB,
            timestamp=datetime.now()
        )
        
        # 오늘 이후의 일정만 필터링 후 정렬
        upcoming = [s for s in schedules if s.get("d_day", -1) >= 0]
        # d_day는 sub_server에서 이미 계산되어 옴
        
        if not upcoming:
            embed.description = "현재 등록된 미래 일정이 없습니다."
            return embed

        for s in upcoming[:25]:  # 최대 25개 필드
            d_day = s["d_day"]
            status = "🚨 당일!" if d_day == 0 else f"📅 D-{d_day}"
            embed.add_field(
                name=f"{status} | {s['title']}",
                value=f"마감: `{s['due_date']}`",
                inline=False
            )
        
        embed.set_footer(text="이 메시지는 주기적으로 자동 업데이트됩니다.")
        return embed

    async def update_dashboard(self, bot: discord.Client, channel_id: int, content_type: str):
        """특정 채널의 대시보드 메시지를 관리한다 (없으면 생성, 있으면 수정)."""
        channel = bot.get_channel(channel_id)
        if not channel:
            print(f"⚠️ 대시보드 채널({content_type})을 찾을 수 없습니다: {channel_id}")
            return

        # 채널에 보낼 수 있는지 권한 체크
        permissions = channel.permissions_for(channel.guild.me)
        if not permissions.send_messages or not permissions.read_message_history:
            print(f"🚫 대시보드 채널({content_type}) 권한 부족 (메시지 보내기, 히스토리 읽기)")
            return

        # 채널의 마지막 메시지를 확인 (본인이 보낸 것)
        last_msg = None
        try:
            async for message in channel.history(limit=5):
                if message.author == bot.user:
                    last_msg = message
                    break
        except Exception as e:
            print(f"❌ 채널 히스토리 읽기 실패: {e}")

        schedules = await self.fetch_schedules()
        # print(f"📊 {content_type} 업데이트를 위해 {len(schedules)}개 일정 로드됨")

        try:
            if content_type == "dday":
                embed = self.get_dday_view(schedules)
                if last_msg:
                    await last_msg.edit(content=None, embed=embed)
                else:
                    await channel.send(embed=embed)
            
            elif content_type == "calendar":
                content = self.get_calendar_view(schedules)
                if last_msg:
                    await last_msg.edit(content=content, embed=None)
                else:
                    await channel.send(content=content)
            
            # print(f"✅ {content_type} 대시보드 업데이트 완료")
        except Exception as e:
            print(f"❌ {content_type} 대시보드 메시지 전송 실패: {e}")

    async def refresh_once(self, bot: discord.Client):
        """대시보드를 즉시 1회 새로고침한다."""
        if not bot.is_ready():
            return
            
        try:
            if self.d_day_channel_id:
                await self.update_dashboard(bot, self.d_day_channel_id, "dday")
            if self.cal_channel_id:
                await self.update_dashboard(bot, self.cal_channel_id, "calendar")
            # print("✨ 대시보드 강제 새로고침 완료")
        except Exception as e:
            print(f"대시보드 강제 새로고침 오류: {e}")

    async def start(self, bot: discord.Client):
        """대시보드 업데이트 루프 시작."""
        await bot.wait_until_ready()
        print(f"📊 대시보드 서비스 가동 (D-day: {self.d_day_channel_id}, Cal: {self.cal_channel_id})")

        while not bot.is_closed():
            await self.refresh_once(bot)
            await asyncio.sleep(self.update_interval)
