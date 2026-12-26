import os
import io
import threading
import datetime
from flask import Flask
from PIL import Image, ImageDraw, ImageFont
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# ⚠️ သင့် Bot Token ထည့်ပါ
BOT_TOKEN = "9070526305:AAGcjWvQYLL6fiQUnMqeCCwwRcaX-EcUwD4"

# Render Port Binding အတွက် Flask Server
app = Flask(__name__)

@app.route('/')
def home():
    return "UAE 2D Calendar Bot is Live!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
def create_uae_6_tables():
    img = Image.new("RGB", (900, 1150), "white")
    draw = ImageDraw.Draw(img)
    green = "#065324"

    try:
        font_bold = ImageFont.truetype("arialbd.ttf", 18)
        font_reg = ImageFont.truetype("arial.ttf", 14)
    except:
        font_bold = font_reg = ImageFont.load_default()

    def draw_grid(x, y, cols, rows, cell_w, cell_h):
        for r in range(rows):
            for c in range(cols):
                x1, y1 = x + c * cell_w, y + r * cell_h
                draw.rectangle([x1, y1, x1 + cell_w, y1 + cell_h], outline="black", width=1)

    # အပေါ်တန်း ဇယား ၃ ခု
    draw_grid(30, 30, 3, 22, 45, 20)
    draw.rectangle([30, 470, 165, 495], fill=green, outline="black")
    draw.text((65, 474), "UAE 2D", fill="white", font=font_bold)

    draw_grid(195, 30, 3, 22, 45, 20)
    draw.rectangle([195, 470, 330, 495], fill=green, outline="black")
    draw.text((230, 474), "UAE 2D", fill="white", font=font_bold)

    draw_grid(360, 30, 12, 22, 42, 22)
    draw.text((575, 520), "UAE 2D", fill="black", font=font_bold)

    # အောက်တန်း ဇယား ၃ ခု
    bottom_tabs = [(40, "TIME"), (340, "11:30"), (640, "3:30")]
    for bx, label in bottom_tabs:
        by, w = 570, 210
        draw.rectangle([bx, by, bx + w, by + 28], fill="white", outline="black")
        draw.text((bx + 10, by + 5), "UAE 2D", fill="black", font=font_bold)
        draw.rectangle([bx, by + 28, bx + w, by + 56], fill=green, outline="black")
        draw.text((bx + 75, by + 33), label, fill="white", font=font_bold)
        draw_grid(bx, by + 56, 3, 20, 70, 24)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

async def show_6_tables(update: Update, context: ContextTypes.DEFAULT_TYPE):
    buf = create_uae_6_tables()
    await update.message.reply_photo(photo=buf, caption="UAE 2D ဇယားကွက် ၆ ခု")

def create_uae_2d_calendar(start_date_str="26.12.2026", first_row_nums=None):
    if first_row_nums is None:
        first_row_nums = ["39", "61", "90", "40", "28", "20"]

    width = 1200
    margin_x = 20
    margin_y = 20
    gap = 50
    table_w = (width - (margin_x * 2) - gap) // 2

    header_h = 50
    subheader_h = 40
    row_h = 42
    num_rows = 25
    footer_h = 45

    table_h = header_h + subheader_h + (row_h * num_rows) + footer_h
    height = table_h + (margin_y * 2)

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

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

    curr_date = datetime.datetime.strptime(start_date_str, "%d.%m.%Y")
    dates = []
    while len(dates) < 50:
        if curr_date.weekday() != 4:
            dates.append(curr_date.strftime("%d.%m.%Y"))
        curr_date += datetime.timedelta(days=1)

    left_dates = dates[:25]
    right_dates = dates[25:]

    tables = [
        {"x": margin_x, "dates": left_dates, "is_left": True},
        {"x": margin_x + table_w + gap, "dates": right_dates, "is_left": False}
    ]

    col_ratios = [0.28, 0.12, 0.12, 0.12, 0.12, 0.12, 0.12]
    headers = ["DATE / TIME", "9:30", "11:30", "1:30", "3:30", "5:30", "7:30"]

    for tbl in tables:
        tx = tbl["x"]
        ty = margin_y

        draw.rectangle([tx, ty, tx + table_w, ty + header_h], fill=green)
        draw.text((tx + table_w // 2, ty + header_h // 2), "UAE 2D CALENDAR", fill="white", font=font_title, anchor="mm")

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

        grid_y = sub_y + subheader_h
        for r in range(num_rows):
            ry = grid_y + (r * row_h)
            cur_x = tx
            for c in range(7):
                cw = int(table_w * col_ratios[c])
                if c == 6:
                    cw = (tx + table_w) - cur_x
                draw.rectangle([cur_x, ry, cur_x + cw, ry + row_h], outline=border_color, width=1)

                if c == 0:
                    draw.text((cur_x + cw // 2, ry + row_h // 2), tbl["dates"][r], fill="black", font=font_date, anchor="mm")
                elif tbl["is_left"] and r == 0 and (c - 1) < len(first_row_nums):
                    draw.text((cur_x + cw // 2, ry + row_h // 2), first_row_nums[c - 1], fill="black", font=font_num, anchor="mm")

                cur_x += cw

        foot_y = grid_y + (num_rows * row_h)
        draw.rectangle([tx, foot_y, tx + table_w, foot_y + footer_h], fill=green)
        draw.text((tx + table_w // 2, foot_y + footer_h // 2), "UAE 2D", fill="white", font=font_title, anchor="mm")

    txt_img = Image.new("RGBA", (400, 40), (255, 255, 255, 0))
    txt_draw = ImageDraw.Draw(txt_img)
    txt_draw.text((200, 20), "CLOSE EVERY FRIDAY", fill=green, font=font_fri, anchor="mm")
    rotated_txt = txt_img.rotate(-90, expand=True)
    img.paste(rotated_txt, (width // 2 - rotated_txt.width // 2, height // 2 - rotated_txt.height // 2), rotated_txt)

    bio = io.BytesIO()
    img.save(bio, format="PNG")
    bio.seek(0)
    return bio

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("📅 Auto Date (အပြည့်ထုတ်မည်)", callback_data="auto_date")]]
    await update.message.reply_text("UAE 2D Calendar ထုတ်ရန် အောက်ပါခလုတ်ကို နှိပ်ပါ-", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "auto_date":
        today_str = datetime.datetime.now().strftime("%d.%m.%Y")
        photo = create_uae_2d_calendar(start_date_str=today_str)
        await query.message.reply_photo(photo=photo, caption=f"✅ {today_str} မှစ၍ ရက် ၅၀ စာ ဇယားအပြည့် ထုတ်ပြီးပါပြီ။")

if __name__ == "__main__":
    # Flask Server ကို နောက်ကွယ်မှ အရင်ဖွင့်မည်
    threading.Thread(target=run_flask, daemon=True).start()
    
    bot_app = ApplicationBuilder().token(BOT_TOKEN).build()
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(CommandHandler("show", show_6_tables))

    bot_app.add_handler(CallbackQueryHandler(button_handler))
    bot_app.run_polling()
