import os
import io
import threading
import datetime
from flask import Flask
from PIL import Image, ImageDraw, ImageFont
from telegram import Update, InputMediaPhoto
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "9070526305:AAGcjWvQYLL6fiQUnMqeCCwwRcaX-EcUwD4"
current_nums = ["39", "61", "90", "40", "28", "20"]
custom_date = None

app = Flask(__name__)

@app.route('/')
def home():
    return "UAE 2D Calendar Bot is Live!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

def load_font(size):
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "arialbd.ttf"
    ]
    for path in font_paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def get_fonts():
    return load_font(28), load_font(20), load_font(15), load_font(24)

def get_small_fonts():
    return load_font(15), load_font(13), load_font(17)

def create_img_1_calendar(start_date_str=None, nums=None):
    if nums is None:
        nums = current_nums
    width, height = 1320, 1280
    margin_x, margin_y, gap = 25, 25, 55
    table_w = (width - (margin_x * 2) - gap) // 2
    header_h, subheader_h, row_h, num_rows, footer_h = 54, 44, 44, 25, 48

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font_title, font_sub, font_date, font_num = get_fonts()
    green, border_color = "#065324", "#444444"

    dates = []
    if start_date_str:
        curr_date = datetime.datetime.strptime(start_date_str, "%d.%m.%Y")
        while len(dates) < 50:
            if curr_date.weekday() != 4:
                dates.append(curr_date.strftime("%d.%m.%Y"))
            curr_date -= datetime.timedelta(days=1)
    else:
        dates = [""] * 50

    tables = [
        {"x": margin_x, "dates": dates[:25], "is_left": True},
        {"x": margin_x + table_w + gap, "dates": dates[25:], "is_left": False},
    ]
    col_ratios = [0.34, 0.11, 0.11, 0.11, 0.11, 0.11, 0.11]
    headers = ["DATE / TIME", "9:30", "11:30", "1:30", "3:30", "5:30", "7:30"]

    date_col_w = int(table_w * col_ratios[0])
    d_size = 18
    font_date = load_font(d_size)
    while d_size > 10 and draw.textlength("26.12.2026", font=font_date) > (date_col_w - 14):
        d_size -= 1
        font_date = load_font(d_size)

    for tbl in tables:
        tx, ty = tbl["x"], margin_y
        draw.rectangle([tx, ty, tx + table_w, ty + header_h], fill=green, outline="black", width=2)
        draw.text((tx + table_w // 2, ty + header_h // 2), "UAE 2D CALENDAR", fill="white", font=font_title, anchor="mm")

        sub_y = ty + header_h
        draw.rectangle([tx, sub_y, tx + table_w, sub_y + subheader_h], fill=green, outline="black", width=2)
        cur_x = tx
        for i, h_text in enumerate(headers):
            cw = int(table_w * col_ratios[i]) if i < 6 else (tx + table_w) - cur_x
            draw.rectangle([cur_x, sub_y, cur_x + cw, sub_y + subheader_h], outline="white", width=1)
            draw.text((cur_x + cw // 2, sub_y + subheader_h // 2), h_text, fill="white", font=font_sub, anchor="mm")
            cur_x += cw

        grid_y = sub_y + subheader_h
        for r in range(num_rows):
            ry = grid_y + (r * row_h)
            cur_x = tx
            for c in range(7):
                cw = int(table_w * col_ratios[c]) if c < 6 else (tx + table_w) - cur_x
                draw.rectangle([cur_x, ry, cur_x + cw, ry + row_h], outline=border_color, width=1)
                if c == 0 and tbl["dates"][r]:
                    draw.text((cur_x + cw // 2, ry + row_h // 2), tbl["dates"][r], fill="black", font=font_date, anchor="mm")
                elif tbl["is_left"] and r == 0 and (c - 1) < len(nums):
                    draw.text((cur_x + cw // 2, ry + row_h // 2), nums[c - 1], fill="black", font=font_num, anchor="mm")
                cur_x += cw

        foot_y = grid_y + (num_rows * row_h)
        draw.rectangle([tx, foot_y, tx + table_w, foot_y + footer_h], fill=green, outline="black", width=2)
        draw.text((tx + table_w // 2, foot_y + footer_h // 2), "UAE 2D", fill="white", font=font_title, anchor="mm")

    txt_img = Image.new("RGBA", (450, 45), (255, 255, 255, 0))
    ImageDraw.Draw(txt_img).text((225, 22), "CLOSE EVERY FRIDAY", fill=green, font=font_num, anchor="mm")
    rot = txt_img.rotate(-90, expand=True)
    img.paste(rot, (width // 2 - rot.width // 2, height // 2 - rot.height // 2), rot)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf




    
def create_img_2_all_times(nums=None):
    if nums is None:
        nums = current_nums
    digits = list("".join(nums)) if nums else []
    width, height = 840, 1260
    margin = 25
    w = width - margin * 2
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font_title, font_sub, _, font_num = get_fonts()
    green = "#065324"

    draw.rectangle([margin, margin, margin + w, margin + 50], fill="white", outline="black", width=2)
    draw.text((margin + w // 2, margin + 25), "U A E   2 D", fill=green, font=font_title, anchor="mm")

    times = ["9:30", "11:30", "1:30", "3:30", "5:30", "7:30"]
    ty = margin + 50
    tw = w // 6
    for i, t in enumerate(times):
        x1 = margin + i * tw
        x2 = x1 + tw if i < 5 else margin + w
        draw.rectangle([x1, ty, x2, ty + 48], fill=green, outline="white", width=1)
        draw.text(((x1 + x2) // 2, ty + 24), t, fill="white", font=font_sub, anchor="mm")

    gy = ty + 48
    rows, row_h = 24, 44
    cw = w / 12
    for r in range(rows):
        for c in range(12):
            x1 = int(margin + c * cw)
            x2 = int(margin + (c + 1) * cw)
            y1 = gy + r * row_h
            y2 = y1 + row_h
            draw.rectangle([x1, y1, x2, y2], outline="black", width=1)
            if r == 0 and c < len(digits):
                draw.text(((x1 + x2) // 2, (y1 + y2) // 2), digits[c], fill="black", font=font_num, anchor="mm")

    draw.rectangle([margin, gy, margin + w, gy + rows * row_h], outline="black", width=2)
    fy = gy + rows * row_h
    draw.rectangle([margin, fy, margin + w, fy + 50], fill="white", outline="black", width=2)
    draw.text((margin + w // 2, fy + 25), "UAE 2D", fill=green, font=font_title, anchor="mm")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

def create_img_3_six_time(nums=None):
    if nums is None:
        nums = current_nums
    digits = list("".join(nums)) if nums else []
    rows_data = [digits[0:4], digits[4:8], digits[8:12]]
    width, height = 450, 680
    margin = 15
    cell = 32
    w = cell * 4

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_num = get_small_fonts()
    green = "#065324"

    draw.rectangle([margin, margin, margin + w, margin + 28], fill="white", outline="black", width=1)
    draw.text((margin + w // 2, margin + 14), "UAE 2D", fill=green, font=f_title, anchor="mm")

    draw.rectangle([margin, margin + 28, margin + w, margin + 56], fill=green, outline="black", width=1)
    draw.text((margin + w // 2, margin + 42), "6 TIME", fill="white", font=f_sub, anchor="mm")

    cur_y = margin + 60
    block_counts = [3, 3, 3, 3, 3, 1]
    for b_idx, r_count in enumerate(block_counts):
        block_top = cur_y
        for r in range(r_count):
            for c in range(4):
                x1 = margin + c * cell
                x2 = x1 + cell
                y1 = cur_y + r * cell
                y2 = y1 + cell
                draw.rectangle([x1, y1, x2, y2], outline="black", width=1)
                if b_idx == 0 and r < len(rows_data) and c < len(rows_data[r]):
                    draw.text(((x1 + x2) // 2, (y1 + y2) // 2), rows_data[r][c], fill="black", font=f_num, anchor="mm")
        draw.rectangle([margin, block_top, margin + w, block_top + r_count * cell], outline="black", width=1)
        cur_y += r_count * cell + 6

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

def create_img_pair(t1, t2, n1, n2):
    digits = list((n1 or "") + (n2 or ""))
    width, height = 450, 720
    margin = 15
    cell = 32
    w = cell * 4
    rows = 20

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_num = get_small_fonts()
    green = "#065324"

    draw.rectangle([margin, margin, margin + w, margin + 28], fill="white", outline="black", width=1)
    draw.text((margin + w // 2, margin + 14), "UAE 2D", fill=green, font=f_title, anchor="mm")

    hy = margin + 28
    draw.rectangle([margin, hy, margin + w // 2, hy + 28], fill=green, outline="white", width=1)
    draw.text((margin + w // 4, hy + 14), t1, fill="white", font=f_sub, anchor="mm")
    draw.rectangle([margin + w // 2, hy, margin + w, hy + 28], fill=green, outline="white", width=1)
    draw.text((margin + (w * 3) // 4, hy + 14), t2, fill="white", font=f_sub, anchor="mm")
    draw.rectangle([margin, hy, margin + w, hy + 28], outline="black", width=1)

    gy = hy + 28
    for r in range(rows):
        for c in range(4):
            x1 = margin + c * cell
            x2 = x1 + cell
            y1 = gy + r * cell
            y2 = y1 + cell
            draw.rectangle([x1, y1, x2, y2], outline="black", width=1)
            if r == 0 and c < len(digits):
                draw.text(((x1 + x2) // 2, (y1 + y2) // 2), digits[c], fill="black", font=f_num, anchor="mm")
    draw.rectangle([margin, gy, margin + w, gy + rows * cell], outline="black", width=1)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "UAE 2D Bot\n• နေ့စွဲထည့်ရန်: /date 26.12.2026\n• ဂဏန်းထည့်ရန်: 396190402820 (တိုက်ရိုက်ရိုက်ပို့ပါ)\n• ပုံ ၆ ပုံထုတ်ရန်: /show\n• ပြန်ဖျက်ရန်: /clear"
    )

async def set_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global custom_date
    if not context.args:
        await update.message.reply_text("နေ့စွဲထည့်ရန်: /date 26.12.2026")
        return
    try:
        datetime.datetime.strptime(context.args[0], "%d.%m.%Y")
        custom_date = context.args[0]
        await update.message.reply_text(f"သတ်မှတ်ပြီးပါပြီ ({custom_date})")
    except ValueError:
        await update.message.reply_text("နေ့စွဲပုံစံ မှားနေပါသည်။ ဥပမာ: /date 26.12.2026")

async def clear_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global custom_date, current_nums
    custom_date = None
    current_nums = []
    await update.message.reply_text("နေ့စွဲနှင့် ဂဏန်းများ ရှင်းလင်းပြီးပါပြီ။")

async def handle_text_numbers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global current_nums
    text = update.message.text.strip().replace(" ", "")
    if text.isdigit() and len(text) == 12:
        current_nums = [text[i:i+2] for i in range(0, 12, 2)]
        await update.message.reply_text(f"ဂဏန်းများ ထည့်သွင်းပြီးပါပြီ ({', '.join(current_nums)})")

async def show_all_6(update: Update, context: ContextTypes.DEFAULT_TYPE):
    n = current_nums if len(current_nums) == 6 else ["", "", "", "", "", ""]
    photos = [
        create_img_1_calendar(custom_date, n),
        create_img_2_all_times(n),
        create_img_3_six_time(n),
        create_img_pair("9:30", "11:30", n[0], n[1]),
        create_img_pair("1:30", "3:30", n[2], n[3]),
        create_img_pair("5:30", "7:30", n[4], n[5]),
    ]
    media_group = [
        InputMediaPhoto(media=p, caption="UAE 2D ဇယား ၆ ခု" if i == 0 else None)
        for i, p in enumerate(photos)
    ]
    await update.message.reply_media_group(media=media_group)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    bot_app = ApplicationBuilder().token(BOT_TOKEN).build()
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(CommandHandler("date", set_date))
    bot_app.add_handler(CommandHandler("clear", clear_all))
    bot_app.add_handler(CommandHandler("show", show_all_6))
    bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_numbers))
    bot_app.run_polling()
    if not context.args:
        await update.message.reply_text("နေ့စွဲထည့်ရန်: /date 26.12.2026")
        return
    try:
        datetime.datetime.strptime(context.args[0], "%d.%m.%Y")
        custom_date = context.args[0]
        await update.message.reply_text(f"သတ်မှတ်ပြီးပါပြီ ({custom_date})")
    except ValueError:
        await update.message.reply_text("နေ့စွဲပုံစံ မှားနေပါသည်။ ဥပမာ: /date 26.12.2026")

async def clear_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global custom_date, current_nums
    custom_date = None
    current_nums = []
    await update.message.reply_text("နေ့စွဲနှင့် ဂဏန်းများ ရှင်းလင်းပြီးပါပြီ။")

async def handle_text_numbers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global current_nums
    text = update.message.text.strip().replace(" ", "")
    if text.isdigit() and len(text) == 12:
        current_nums = [text[i:i+2] for i in range(0, 12, 2)]
        await update.message.reply_text(f"ဂဏန်းများ ထည့်သွင်းပြီးပါပြီ ({', '.join(current_nums)})")

async def show_all_6(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photos = [
        create_img_1_calendar(custom_date, current_nums),
        create_img_2_all_times(current_nums),
        create_img_3_six_time(current_nums),
        create_img_pair("9:30", "11:30", current_nums[0] if len(current_nums) > 0 else "", current_nums[1] if len(current_nums) > 1 else ""),
        create_img_pair("1:30", "3:30", current_nums[2] if len(current_nums) > 2 else "", current_nums[3] if len(current_nums) > 3 else ""),
        create_img_pair("5:30", "7:30", current_nums[4] if len(current_nums) > 4 else "", current_nums[5] if len(current_nums) > 5 else ""),
    ]
    media_group = [
        InputMediaPhoto(media=p, caption="UAE 2D ဇယား ၆ ခု" if i == 0 else None)
        for i, p in enumerate(photos)
    ]
    await update.message.reply_media_group(media=media_group)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    bot_app = ApplicationBuilder().token(BOT_TOKEN).build()
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(CommandHandler("date", set_date))
    bot_app.add_handler(CommandHandler("clear", clear_all))
    bot_app.add_handler(CommandHandler("show", show_all_6))
    bot_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_numbers))
    bot_app.run_polling()
