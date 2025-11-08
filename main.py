import os
import requests
import pytz
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# 🌴 필수다 정보봇 시작 메시지
async def 시작(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🇵🇭 안녕하세요! 필리핀 정보는 ‘필수다’ 정보봇입니다 😊\n\n/뉴스  /날씨  /환율  중 하나를 입력해보세요!")

# 📰 뉴스 기능 (한국 교민 관련 뉴스 요약)
async def 뉴스(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        url = "https://news.google.com/rss/search?q=필리핀+한국인&hl=ko&gl=KR&ceid=KR:ko"
        res = requests.get(url)
        soup = BeautifulSoup(res.text, "xml")
        items = soup.find_all("item")[:5]

        now_kst = datetime.now(pytz.timezone("Asia/Seoul")).strftime("%Y-%m-%d %H:%M")

        message = "📰 <b>필리핀 내 한국 교민 관련 주요 뉴스</b> 🇵🇭\n\n"
        for item in items:
            title = item.title.text.strip()
            desc = item.description.text.strip().replace("&nbsp;", "")
            pub_date = item.pubDate.text[:25]
            message += f"• <b>{title}</b>\n🕓 {pub_date}\n요약: {desc}\n\n"

        message += f"🕒 기준 시각(한국): {now_kst}"
        await update.message.reply_text(message, parse_mode="HTML")
    except Exception as e:
        await update.message.reply_text("뉴스 정보를 불러오는 중 오류가 발생했습니다 😢")

# 🌤 날씨 기능 (마닐라, 앙헬레스, 세부)
async def 날씨(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cities = {
        "마닐라": "Manila",
        "앙헬레스": "Angeles",
        "세부": "Cebu"
    }

    message = "🌞 ─────── 🌴 <b>필수다 날씨 정보 안내</b> 🌴 ─────── 🌞\n\n"
    try:
        for city_kor, city_eng in cities.items():
            url = f"https://wttr.in/{city_eng}?format=%C+%t+%h"
            res = requests.get(url).text.split()
            condition, temp, humidity = res[0], res[1], res[2]
            message += f"📍 <b>{city_kor}</b>\n날씨: {condition}\n온도: {temp}\n습도: {humidity}\n\n"

        now_ph = datetime.now(pytz.timezone("Asia/Manila")).strftime("%Y-%m-%d %H:%M")
        message += f"🕒 필리핀 현지 시각: {now_ph}"
        await update.message.reply_text(message, parse_mode="HTML")

    except Exception as e:
        await update.message.reply_text("날씨 정보를 불러올 수 없습니다 😢")

# 💰 환율 기능
async def 환율(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        url = "https://api.exchangerate.host/latest?base=PHP"
        data = requests.get(url).json()

        php_krw = 1 / data["rates"]["KRW"]
        php_usd = 1 / data["rates"]["USD"]
        php_usdt = php_usd  # 테더 = 달러 가정

        now_kst = datetime.now(pytz.timezone("Asia/Seoul")).strftime("%Y-%m-%d %H:%M")
        now_ph = datetime.now(pytz.timezone("Asia/Manila")).strftime("%Y-%m-%d %H:%M")

        message = (
            "💰 ─────── 💵 <b>필수다 환율 정보 안내</b> 💵 ─────── 💰\n\n"
            f"💱 <b>[외화 → 페소]</b>\n"
            f"• 원화 → 페소 : {php_krw:.2f}₱\n"
            f"• 달러 → 페소 : {php_usd:.2f}₱\n"
            f"• 테더 → 페소 : {php_usdt:.2f}₱\n\n"
            f"💱 <b>[페소 → 외화]</b>\n"
            f"• 페소 → 원화 : {data['rates']['KRW']:.2f}₩\n"
            f"• 페소 → 달러 : {data['rates']['USD']:.2f}$\n"
            f"• 페소 → 테더 : {data['rates']['USD']:.2f}₮\n\n"
            f"🕒 한국 시각: {now_kst}\n🕒 필리핀 시각: {now_ph}"
        )

        await update.message.reply_text(message, parse_mode="HTML")

    except Exception as e:
        await update.message.reply_text("환율 정보를 불러올 수 없습니다 😢")

# 🧠 메인 함수
def main():
    token = os.getenv("BOT_TOKEN")
    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("시작", 시작))
    app.add_handler(CommandHandler("뉴스", 뉴스))
    app.add_handler(CommandHandler("날씨", 날씨))
    app.add_handler(CommandHandler("환율", 환율))

    print("✅ 필수다 봇이 실행 중입니다...")
    app.run_polling()

if __name__ == "__main__":
    main()
