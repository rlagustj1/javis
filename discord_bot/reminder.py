"""
일정 리마인드 시스템
주기적으로 서브 서버에서 리마인드 대상을 조회하여 Discord로 알림을 전송한다.
"""
import asyncio
import aiohttp
import discord
from datetime import datetime


class ReminderService:
    """D-7, D-3, D-1 일정 리마인드를 Discord로 전송한다."""

    URGENCY_EMOJI = {
        "normal":  "📅",  # D-7
        "warning": "⚠️",  # D-3
        "urgent":  "🚨",  # D-1
    }

    URGENCY_COLOR = {
        "normal":  0x3498DB,  # 파랑
        "warning": 0xF39C12,  # 주황
        "urgent":  0xE74C3C,  # 빨강
    }

    def __init__(self, sub_server_url: str, channel_ids: list[int], check_interval: int = 3600):
        """
        Args:
            sub_server_url: 서브 서버 URL
            channel_ids: 알림을 전송할 Discord 채널 ID 목록
            check_interval: 확인 주기 (초), 기본 1시간
        """
        self.sub_server_url = sub_server_url.rstrip("/")
        self.channel_ids = channel_ids
        self.check_interval = check_interval

    async def fetch_reminders(self) -> list[dict]:
        """서브 서버에서 리마인드 대상을 가져온다."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.sub_server_url}/get_reminders",
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("reminders", [])
        except Exception as e:
            print(f"리마인드 조회 오류: {e}")
        return []

    def build_embed(self, reminder: dict) -> discord.Embed:
        """리마인드 알림용 Discord Embed를 생성한다."""
        urgency = reminder.get("urgency", "normal")
        emoji = self.URGENCY_EMOJI.get(urgency, "📅")
        color = self.URGENCY_COLOR.get(urgency, 0x3498DB)
        d_day = reminder.get("d_day", 0)

        if d_day == 0:
            d_day_text = "오늘 마감!"
        elif d_day == 1:
            d_day_text = "내일 마감!"
        else:
            d_day_text = f"D-{d_day}"

        embed = discord.Embed(
            title=f"{emoji} 일정 알림: {reminder['title']}",
            color=color,
            timestamp=datetime.now(),
        )
        embed.add_field(name="마감일", value=reminder["due_date"], inline=True)
        embed.add_field(name="남은 기간", value=d_day_text, inline=True)
        embed.add_field(name="긴급도", value=urgency.upper(), inline=True)

        if urgency == "urgent":
            embed.set_footer(text="🚨 긴급! 오늘 또는 내일까지 처리해야 합니다.")

        return embed

    async def start(self, bot: discord.Client):
        """리마인드 체크 루프를 시작한다."""
        await bot.wait_until_ready()
        
        channels = []
        for cid in self.channel_ids:
            channel = bot.get_channel(cid)
            if channel:
                channels.append(channel)
            else:
                print(f"⚠️ 리마인드 채널을 찾을 수 없습니다: {cid}")

        if not channels:
            print(f"⚠️ 활성화된 리마인드 채널이 없습니다.")
            return

        channel_names = ", ".join([f"#{c.name}" for c in channels])
        print(f"🔔 리마인드 서비스 시작 (채널: {channel_names}, 주기: {self.check_interval}초)")

        while not bot.is_closed():
            try:
                reminders = await self.fetch_reminders()
                for reminder in reminders:
                    embed = self.build_embed(reminder)
                    for channel in channels:
                        await channel.send(embed=embed)
                    print(f"📨 리마인드 전송 완료 ({len(channels)}개 채널): {reminder['title']}")
            except Exception as e:
                print(f"리마인드 처리 오류: {e}")

            await asyncio.sleep(self.check_interval)
