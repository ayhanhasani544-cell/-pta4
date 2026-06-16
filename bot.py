import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
from yt_dlp import YoutubeDL

# توکن و تنظیمات
BOT_TOKEN = '8850260949:AAFi6v3p_W7jwDyDsABZZ_q9hKXSgANsbog'
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    await message.reply("سلام! اسم آهنگ، خواننده یا بخشی از متن شعر رو بفرست تا برات دانلود کنم. 🎵")

@dp.message_handler()
async def handle_message(message: types.Message):
    query = message.text
    status = await message.reply("🔍 در حال جستجو و دانلود...")
    
    # نام فایل موقت
    file_id = f"song_{message.message_id}"
    filename = f"{file_id}.mp3"
    
    # تنظیمات دانلود
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': f'{file_id}.%(ext)s',
        'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}],
        'quiet': True,
        'no_warnings': True,
    }

    try:
        loop = asyncio.get_event_loop()
        # جستجو در SoundCloud (برای پایداری بیشتر)
        # SoundCloud در پیدا کردن آهنگ با متن شعر هم عالی عمل می‌کند
        with YoutubeDL(ydl_opts) as ydl:
            await loop.run_in_executor(None, lambda: ydl.download([f"scsearch1:{query}"]))
        
        if os.path.exists(filename):
            with open(filename, 'rb') as f:
                # ارسال به صورت فایل آهنگ (Audio)
                audio_msg = await message.reply_audio(f, caption=f"🎵 {query}")
                
                # باز کردن مجدد فایل برای ارسال به صورت Voice
                f.seek(0)
                await message.reply_voice(f, caption=f"🎤 نسخه صوتی (Voice)")
            
            # حذف فایل بعد از ارسال
            os.remove(filename)
            await status.delete()
        else:
            await status.edit_text("❌ متاسفانه آهنگ پیدا نشد. لطفاً اسم دقیق‌تر یا متن دیگری بفرستید.")
            
    except Exception as e:
        print(f"Error: {e}")
        await status.edit_text("❌ خطا در دانلود. لطفاً دوباره تلاش کنید.")

if __name__ == '__main__':
    print("ربات در حال اجراست...")
    executor.start_polling(dp, skip_updates=True)
