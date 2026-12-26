import io
import datetime
from PIL import Image, ImageDraw, ImageFont
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

BOT_TOKEN = "9070526305:AAGcjWvQYLL6fiQUnMqeCCwwRcaX-EcUwD4"

def create_uae_2d_calendar(start_date_str="26.12.2026", first_row_nums=None):
    if first_row_nums is None:
        first_row_nums = ["39", "61", "90", "40", "28", "20"]

    # ပုံအရွယ်အစား (အပေါ်/အောက် အဖြူကွက် မကျန်စေရန် အတိအကျ တွက်ချက်ထားသည်)
    width = 1200
    margin_x = 20
    margin_y = 20
    gap = 50  # အလယ်မှ CLOSE EVERY FRIDAY စာသားနေရာ
    table_w = (width - (margin_x * 2) - gap) // 2

    header_h = 50
    subheader_h = 40
    row_h = 42
    num_rows = 25  # ဘယ် ၂၅ ကွက်၊ ညာ ၂၅ ကွက်
    footer_h = 45

    table_h = header_h + subheader_h + (row_h * num_rows) + footer_h
    height = table_h + (margin_y * 2)

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    # ဖောင့် သတ်မှတ်ခြင်း
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 26)
        font_sub = ImageFont.truetype("arialbd.ttf", 16)
        font_date = ImageFont.truetype("arialbd.ttf", 17)
        font_num = ImageFont.truetype("arialbd.ttf", 22)
        font_fri = ImageFont.truetype("arialbd.ttf", 22)
    except:
        font_title = font_sub = font_date = font_num = font_fri = ImageFont.load_default()

    green = "#0b5324"
    border_color = "#666666"

    # ရက်စွဲ ၅၀ ရက်စာ တွက်ချက်ခြင်း (သောကြာနေ့ ကျော်မည်)
    curr_date = datetime.datetime.strptime(start_date_str, "%d.%m.%Y")
    dates = []
    while len(dates) < 50:
        if curr_date.weekday() != 4:  # 4 = Friday
            dates.append(curr_date.strftime("%d.%m.%Y"))
        curr_date += datetime.timedelta(days=1)

    left_dates = dates[:25]
    right_dates = dates[25:]

    # ဇယား ၂ ခု (ဘယ်/ညာ) ရေးဆွဲခြင်း
    tables = [
        {"x": margin_x, "dates": left_dates, "is_left": True},
        {"x": margin_x + table_w + gap, "dates": right_dates, "is_left": False}
    ]

    col_ratios = [0.28, 0.12, 0.12, 0.12, 0.12, 0.12, 0.12]
    headers = ["DATE / TIME", "9:30", "11:30", "1:30", "3:30", "5:30", "7:30"]

    for tbl in tables:
        tx = tbl["x"]
        ty = margin_y

        # အပေါ်ဆုံး အစိမ်းရောင် ခေါင်းစဉ်
        draw.rectangle([tx, ty, tx + table_w, ty + header_h], fill=green)
        draw.text((tx + table_w // 2, ty + header_h // 2), "UAE 2D CALENDAR", fill="white", font=font_title, anchor="mm")

        # ဒုတိယ အစိမ်းရောင် အချိန်ဇယားတန်း
        sub_y = ty + header_h
        draw.rectangle([tx, sub_y, tx + table_w, sub_y + subheader_h], fill=green)

        cur_x = tx
        for i, h_text in enumerate(headers):
            cw = int(table_w * col_ratios[i])
            if i == len(headers) - 1:
                cw = (tx + table_w) - cur_x
            draw.rectangle([cur_x, sub_y, cur_x + cw, sub_y + subheader_h], outline="white", width=1)
            draw.text((cur_x + cw // 2, sub_y + subheader_h // 2), h_text, fill="white", font=font_sub, anchor="mm")
            cur_x += cw

        # ဇယားကွက်အသေးလေးများ (၂၅ ကြောင်း အပြည့်)
        grid_y = sub_y + subheader_h
        for r in range(num_rows):
            ry = grid_y + (r * row_h)
            cur_x = tx
            for c in range(7):
                cw = int(table_w * col_ratios[c])
                if c == 6:
                    cw = (tx + table_w) - cur_x
                draw.rectangle([cur_x, ry, cur_x + cw, ry + row_h], outline=border_color, width=1)

                # ပထမကော်လံတွင် ရက်စွဲထည့်ခြင်း
                if c == 0:
                    draw.text((cur_x + cw // 2, ry + row_h // 2), tbl["dates"][r], fill="black", font=font_date, anchor="mm")
                # ဘယ်ဘက် ပထမတန်းတွင် နမူနာဂဏန်းများ ထည့်ခြင်း
                elif tbl["is_left"] and r == 0 and (c - 1) < len(first_row_nums):
                    draw.text((cur_x + cw // 2, ry + row_h // 2), first_row_nums[c - 1], fill="black", font=font_num, anchor="mm")

                cur_x += cw

        # အောက်ဆုံး အစိမ်းရောင် ပိတ်တန်း
        foot_y = grid_y + (num_rows * row_h)
        draw.rectangle([tx, foot_y, tx + table_w, foot_y + footer_h], fill=green)
        draw.text((tx + table_w // 2, foot_y + footer_h // 2), "UAE 2D", fill="white", font=font_title, anchor="mm")

    # အလယ်မှ CLOSE EVERY FRIDAY စာသား (ဒေါင်လိုက်)
    txt_img = Image.new("RGBA", (400, 40), (255, 255, 255, 0))
    txt_draw = ImageDraw.Draw(txt_img)
    txt_draw.text((200, 20), "CLOSE EVERY FRIDAY", fill=green, font=font_fri, anchor="mm")
    rotated_txt = txt_img.rotate(-90, expand=True)
    img.paste(rotated_txt, (width // 2 - rotated_txt.width // 2, height // 2 - rotated_txt.height // 2), rotated_txt)

    bio = io.BytesIO()
    img.save(bio, format="PNG")
    bio.seek(0)
    return bio

# Bot Command နှင့် Auto Date ခလုတ်
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("📅 Auto Date (အပြည့်ထုတ်မည်)", callback_data="auto_date")]]
    await update.message.reply_text("UAE 2D Calendar ထုတ်ရန် အောက်ပါခလုတ်ကို နှိပ်ပါ-", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "auto_date":
        # ယနေ့ရက်စွဲမှစ၍ အကွက် ၅၀ အပြည့် ထုတ်ပေးမည်
        today_str = datetime.datetime.now().strftime("%d.%m.%Y")
        photo = create_uae_2d_calendar(start_date_str=today_str)
        await query.message.reply_photo(photo=photo, caption=f"✅ {today_str} မှစ၍ ရက် ၅၀ စာ ဇယားအပြည့် ထုတ်ပြီးပါပြီ။")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()
