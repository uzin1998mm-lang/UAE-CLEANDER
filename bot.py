import os, re, json, io, base64, threading, urllib.request
from datetime import datetime, timezone, timedelta
from flask import Flask
from PIL import Image, ImageDraw, ImageFont
from telegram import Update, InputMediaPhoto
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "9070526305:AAEkjP5n2MxKJ6mp80IcSRYs3qYDFRhzQGI"
GH_TOKEN = os.environ.get("GH_TOKEN", "")
GH_REPO = os.environ.get("GH_REPO", "uzin1998mm-lang/UAE-CLEANDER")
DATA_FILE = "uae_cal_data.json"
MM_TZ = timezone(timedelta(hours=6, minutes=30))

INIT_UAE = [
    ["26.12.2026","39","61","90","40","28","20"],
    ["27.12.2026","13","20","36","60","28","75"],
    ["28.12.2026","41","56","71","23","39","88"],
    ["29.12.2026","09","57","37","83","46","16"],
    ["30.12.2026","20","15","76","60","47","99"],
    ["31.12.2026","42","17","68","38","79","49"],
    ]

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

def gh_sync(mode="GET", rows=None):
    if not GH_TOKEN:
        return None
    url = "https://" + ".".join(["api", "github", "com"]) + f"/repos/{GH_REPO}/contents/{DATA_FILE}"
    headers = {
        "Authorization": f"token {GH_TOKEN}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "UAE-Cal-Bot"
    }
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as r:
            res = json.loads(r.read().decode())
            sha = res.get("sha")
            old_rows = json.loads(base64.b64decode(res["content"]).decode("utf-8"))
    except Exception:
        sha = None
        old_rows = None

    if mode == "GET":
        return old_rows

    if mode == "PUT" and rows is not None:
        raw_b64 = base64.b64encode(json.dumps(rows, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")
        payload = {"message": "Update UAE calendar data", "content": raw_b64}
        if sha:
            payload["sha"] = sha
        try:
            put_req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="PUT")
            urllib.request.urlopen(put_req, timeout=8)
        except Exception as e:
            print(f"GH Save Err: {e}", flush=True)

def load_rows():
    rows = None
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                rows = json.load(f)
        except Exception:
            rows = None
    if not rows:
        rows = gh_sync("GET")
    if not rows:
        rows = [list(r) for r in INIT_UAE]
        save_rows(rows)
    return rows

def save_rows(rows):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    gh_sync("PUT", rows)

def to_buf(img):
    b = io.BytesIO()
    img.save(b, format="PNG")
    b.seek(0)
    return b

def create_img_1_calendar(rows):
    width, height = 1320, 1280
    margin_x, margin_y, gap = 25, 25, 55
    table_w = (width - (margin_x * 2) - gap) // 2
    header_h, subheader_h, row_h, num_rows, footer_h = 54, 44, 44, 25, 48

    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)
    font_title, font_sub, font_num = load_font(28), load_font(20), load_font(24)
    font_spine = load_font(18)
    green, border_color = "#065324", "#444444"

    tables = [
        {"x": margin_x, "rows": rows[:num_rows]},
        {"x": margin_x + table_w + gap, "rows": rows[num_rows:num_rows * 2]},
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
        cx = tx
        for i, h_txt in enumerate(headers):
            cw = int(table_w * col_ratios[i]) if i < 6 else (tx + table_w - cx)
            draw.rectangle([cx, sub_y, cx + cw, sub_y + subheader_h], fill=green, outline="black", width=2)
            draw.text((cx + cw // 2, sub_y + subheader_h // 2), h_txt, fill="white", font=font_sub, anchor="mm")
            cx += cw

        cur_y = sub_y + subheader_h
        t_rows = tbl["rows"]
        for r_i in range(num_rows):
            row_data = t_rows[r_i] if r_i < len(t_rows) else [""] * 7
            cx = tx
            for c_i in range(7):
                cw = int(table_w * col_ratios[c_i]) if c_i < 6 else (tx + table_w - cx)
                draw.rectangle([cx, cur_y, cx + cw, cur_y + row_h], fill="white", outline=border_color, width=1)
                val = row_data[c_i] if c_i < len(row_data) else ""
                if val:
                    f_use = font_date if c_i == 0 else font_num
                    draw.text((cx + cw // 2, cur_y + row_h // 2), val, fill="black", font=f_use, anchor="mm")
                cx += cw
            cur_y += row_h

        draw.rectangle([tx, cur_y, tx + table_w, cur_y + footer_h], fill=green, outline="black", width=2)
        draw.text((tx + table_w // 2, cur_y + footer_h // 2), "UAE 2D", fill="white", font=font_sub, anchor="mm")

    spine_txt = "CLOSE EVERY FRIDAY"
    txt_img = Image.new("RGBA", (420, 40), (0, 0, 0, 0))
    ImageDraw.Draw(txt_img).text((210, 20), spine_txt, fill=green, font=font_spine, anchor="mm")
    rot = txt_img.rotate(270, expand=True)
    img.paste(rot, (width // 2 - rot.width // 2, height // 2 - rot.height // 2), rot)
    return to_buf(img)
def create_small_pair(cols, idxs, rows):
    n_rows = max(17, len(rows))
    cw, rh = 52, 48
    tw = len(cols) * 2 * cw
    W, H = 620, n_rows * rh + 130
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    ft, fh, fn = load_font(22), load_font(18), load_font(24)
    x0, y0 = 20, 20
    d.rectangle([x0, y0, x0 + tw, y0 + 44], fill="white", outline="#333333", width=1)
    d.text((x0 + tw // 2, y0 + 22), "UAE 2D", fill="#065324", font=ft, anchor="mm")
    for i, h in enumerate(cols):
        d.rectangle([x0 + i * 2 * cw, y0 + 44, x0 + (i + 1) * 2 * cw, y0 + 84], fill="#065324", outline="#333333", width=1)
        d.text((x0 + (2 * i + 1) * cw, y0 + 64), h, fill="white", font=fh, anchor="mm")
    y0 += 84
    rec = rows[-n_rows:]
    for r in range(n_rows):
        vals = rec[r][1:] if r < len(rec) else []
        digs = [ch for idx in idxs for ch in ((list(vals[idx]) + ["", ""])[:2] if idx < len(vals) else ["", ""])]
        for c in range(len(digs)):
            d.rectangle([x0 + c * cw, y0, x0 + (c + 1) * cw, y0 + rh], fill="white", outline="#333333", width=1)
            if digs[c]:
                d.text((x0 + c * cw + cw // 2, y0 + rh // 2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
    return to_buf(img)

def create_all_6_times(rows):
    n_rows = max(17, len(rows))
    cw, rh = 52, 48
    tw = 4 * cw
    total_sub_rows = n_rows + 1
    W, H = 620, total_sub_rows * rh + 130
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    ft, fh, fn = load_font(22), load_font(17), load_font(24)
    x0, y0 = 20, 20
    d.rectangle([x0, y0, x0 + tw, y0 + 44], fill="white", outline="#333333", width=1)
    d.text((x0 + tw // 2, y0 + 22), "UAE 2D", fill="#065324", font=ft, anchor="mm")
    d.rectangle([x0, y0 + 44, x0 + tw, y0 + 84], fill="#065324", outline="#333333", width=1)
    d.text((x0 + tw // 2, y0 + 64), "6 TIME", fill="white", font=fh, anchor="mm")
    y0 += 84
    rec = rows[-n_rows:]
    all_pairs = []
    for r in range(n_rows):
        vals = rec[r][1:] if r < len(rec) else []
        all_pairs.append((vals[0] if len(vals) > 0 else "", vals[1] if len(vals) > 1 else ""))
        all_pairs.append((vals[2] if len(vals) > 2 else "", vals[3] if len(vals) > 3 else ""))
        all_pairs.append((vals[4] if len(vals) > 4 else "", vals[5] if len(vals) > 5 else ""))
    while len(all_pairs) < total_sub_rows:
        all_pairs.append(("", ""))
    for idx in range(total_sub_rows):
        a, b = all_pairs[idx] if idx < len(all_pairs) else ("", "")
        digs = list((a + "  ")[:2]) + list((b + "  ")[:2])
        for c in range(4):
            d.rectangle([x0 + c * cw, y0, x0 + (c + 1) * cw, y0 + rh], fill="white", outline="#333333", width=1)
            if digs[c].strip():
                d.text((x0 + c * cw + cw // 2, y0 + rh // 2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
        if (idx + 1) % 3 == 0 and idx < total_sub_rows - 1:
            y0 += 12
    return to_buf(img)


def create_wide_6(rows):
    n_rows = max(17, len(rows))
    cw, rh = 65, 54
    tw = 12 * cw
    W, H = tw + 60, n_rows * rh + 160
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    ft, fh, fn = load_font(28), load_font(20), load_font(28)
    x0, y0 = 30, 25
    d.rectangle([x0, y0, x0 + tw, y0 + 48], fill="white", outline="black", width=2)
    d.text((x0 + tw // 2, y0 + 24), "U A E   2 D", fill="#065324", font=ft, anchor="mm")
    times = ["9:30", "11:30", "1:30", "3:30", "5:30", "7:30"]
    for i, t in enumerate(times):
        d.rectangle([x0 + i * 2 * cw, y0 + 48, x0 + (i + 1) * 2 * cw, y0 + 96], fill="#065324", outline="black", width=2)
        d.text((x0 + (2 * i + 1) * cw, y0 + 72), t, fill="white", font=fh, anchor="mm")
    y0 += 96
    rec = rows[-n_rows:]
    for r in range(n_rows):
        vals = rec[r][1:] if r < len(rec) else []
        digs = [ch for idx in range(6) for ch in ((list(vals[idx]) + ["", ""])[:2] if idx < len(vals) else ["", ""])]
        for c in range(12):
            d.rectangle([x0 + c * cw, y0, x0 + (c + 1) * cw, y0 + rh], fill="white", outline="black", width=2)
            if digs[c]:
                d.text((x0 + c * cw + cw // 2, y0 + rh // 2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
    d.rectangle([x0, y0, x0 + tw, y0 + 48], fill="white", outline="black", width=2)
    d.text((x0 + tw // 2, y0 + 24), "UAE 2D", fill="#065324", font=ft, anchor="mm")
    return to_buf(img)

async def send_all_calendars(update: Update):
    rows = load_rows()
    media = [
        InputMediaPhoto(create_img_1_calendar(rows)),
        InputMediaPhoto(create_small_pair(["9:30", "11:30"], [0, 1], rows)),
        InputMediaPhoto(create_small_pair(["1:30", "3:30"], [2, 3], rows)),
        InputMediaPhoto(create_small_pair(["5:30", "7:30"], [4, 5], rows)),
        InputMediaPhoto(create_all_6_times(rows)),
        InputMediaPhoto(create_wide_6(rows)),
    ]
    await update.message.reply_media_group(media=media)

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = (
        "🇦🇪 UAE 2D CALENDAR BOT\n\n"
        "• /show - ကလင်ဒါပုံ ၆ ပုံလုံး ထုတ်ယူရန်\n\n"
        "✏️ နေ့စဉ် ဂဏန်းထည့်ရန်:\n"
        "1) ဂဏန်း ၆ လုံးချည်း ပို့လျှင် ဒီနေ့ရက်စွဲဖြင့် ထည့်ပေးမည်:\n"
        "   ဥပမာ: 11 22 33 44 55 66\n"
        "2) ရက်စွဲနှင့် တွဲပို့လျှင် သတ်မှတ်ရက်စွဲဖြင့် ထည့်ပေးမည်:\n"
        "   ဥပမာ: 28.12.2026 11 22 33 44 55 66"
    )
    await update.message.reply_text(txt)

async def cmd_show(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_all_calendars(update)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = (update.message.text or "").strip()
    if not txt:
        return

    m_date = re.match(r'^(\d{1,2}\.\d{1,2}\.\d{4})\s+(.+)$', txt)
    if m_date:
        parts = m_date.group(1).split(".")
        dt_str = f"{int(parts[0]):02d}.{int(parts[1]):02d}.{parts[2]}"
        nums = re.findall(r'\d{1,2}', m_date.group(2))[:6]
    else:
        dt_str = datetime.now(MM_TZ).strftime("%d.%m.%Y")
        nums = re.findall(r'\d{1,2}', txt)[:6]

    if not nums:
        return

    while len(nums) < 6:
        nums.append("")

    rows = load_rows()
    updated = False
    for r in rows:
        if r[0] == dt_str:
            r[1:] = nums
            updated = True
            break
    if not updated:
        rows.append([dt_str] + nums)
        rows.sort(key=lambda x: datetime.strptime(x[0], "%d.%m.%Y"))

    save_rows(rows)
    await send_all_calendars(update)

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", cmd_start))
    application.add_handler(CommandHandler("show", cmd_show))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    print("UAE 2D Calendar Bot Running...", flush=True)
    application.run_polling()
