import os, re, json, io, threading, asyncio, base64, urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler
from PIL import Image, ImageDraw, ImageFont
from telegram import Update, InputMediaPhoto
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

UAE_BOT_TOKEN = "9070526305:AAGcjWvQYLL6fiQUnMqeCCwwRcaX-EcUwD4"
UAE_CHANNEL = ""  # Channel သို့ အလိုလိုပို့ချင်လျှင် "@ChannelUsername" ထည့်ပါ

INIT_UAE = [
    ["26.12.2026", "", "", "", "", "", ""],
]

class KeepAlive(BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def do_HEAD(self): self.send_response(200); self.end_headers()

GH_TOKEN = os.environ.get("GH_TOKEN", "")
GH_REPO = "uzin1998mm-lang/UAE-CLEANDER"

def gh_req(fn, method="GET", body=None):
    if not GH_TOKEN: return None
    req = urllib.request.Request(f"https://github.com{GH_REPO}/contents/{fn}", data=json.dumps(body).encode() if body else None, headers={"Authorization": f"token {GH_TOKEN}", "Accept": "application/vnd.github.v3+json", "Content-Type": "application/json"}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read().decode())
    except Exception: return None

def load_data():
    fn = "uae_data.json"
    if not os.path.exists(fn):
        if res := gh_req(fn):
            d = json.loads(base64.b64decode(res["content"]).decode())
            with open(fn, "w") as f: json.dump(d, f)
            return d
        d = {"rows": [{"date": r[0], "vals": r[1:]} for r in INIT_UAE]}
        save_data(d); return d
    with open(fn, "r") as f: return json.load(f)

def save_data(d):
    fn = "uae_data.json"
    with open(fn, "w") as f: json.dump(d, f)
    if GH_TOKEN:
        res = gh_req(fn)
        body = {"message": f"update {fn}", "content": base64.b64encode(json.dumps(d).encode()).decode()}
        if res and "sha" in res: body["sha"] = res["sha"]
        gh_req(fn, "PUT", body)

def font(sz, b=False):
    paths = ["/usr/share/fonts/truetype/noto/NotoSansMyanmar-Bold.ttf", "/usr/share/fonts/truetype/padauk/Padauk-Bold.ttf"]
    paths += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def to_buf(img):
    b = io.BytesIO(); img.save(b, format="PNG"); b.seek(0); return b

def draw_uae_cal(data):
    W, H = 900, 1390
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    ft, fh, fn = font(28), font(15), font(22)
    rows = [r for r in data["rows"] if (lambda p: int(p[2])*10000 + int(p[1])*100 + int(p[0]))(r["date"].split(".")) >= 20261226]
    for x0, rlist in [(15, rows[:22]), (475, rows[22:44])]:
        d.rectangle([x0, 15, x0+410, 63], fill="#004D25"); d.text((x0+205, 39), "UAE 2D CALENDAR", fill="white", font=ft, anchor="mm")
        cx, y = x0, 63
        for j, h in enumerate(["DATE / TIME", "9:30", "11:30", "1:30", "3:30", "5:30", "7:30"]):
            cw = 110 if j == 0 else 50
            d.rectangle([cx, y, cx+cw, y+36], fill="#004D25", outline="black", width=1); d.text((cx+cw//2, y+18), h, fill="white", font=fh, anchor="mm")
            cx += cw
        y += 36
        for ri in range(22):
            row = rlist[ri] if ri < len(rlist) else {"date": "", "vals": [""]*6}
            cx = x0; d.rectangle([cx, y, cx+110, y+48], fill="white", outline="black", width=1); d.text((cx+55, y+24), row["date"], fill="black", font=fh, anchor="mm"); cx += 110
            for ci in range(6):
                v = row["vals"][ci] if ci < len(row["vals"]) else ""
                d.rectangle([cx, y, cx+50, y+48], fill="white", outline="black", width=1); d.text((cx+25, y+24), v, fill="black", font=fn, anchor="mm"); cx += 50
            y += 48
        d.rectangle([x0, y, x0+410, y+42], fill="#004D25"); d.text((x0+205, y+21), "UAE 2D", fill="white", font=ft, anchor="mm")
    txt_img = Image.new("RGBA", (650, 45), (0,0,0,0))
    ImageDraw.Draw(txt_img).text((325, 22), "CLOSE EVERY FRIDAY", fill="#004D25", font=font(20, True), anchor="mm")
    rot = txt_img.rotate(270, expand=True)
    img.paste(rot, (450 - rot.width//2, 695 - rot.height//2), rot)
    return to_buf(img)
  def draw_uae_big(data):
    cw, rh = 55, 44
    W, H = 12*cw + 60, 21*rh + 150
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); ft, fn = font(28), font(24)
    x0, y0 = 30, 20
    d.rectangle([x0, y0, x0+12*cw, y0+40], fill="white", outline="black", width=2); d.text((W//2, y0+20), "U A E   2 D", fill="#004D25", font=ft, anchor="mm"); y0 += 40
    for i, h in enumerate(["9:30", "11:30", "1:30", "3:30", "5:30", "7:30"]):
        d.rectangle([x0+i*2*cw, y0, x0+(i+1)*2*cw, y0+40], fill="#004D25", outline="black", width=2); d.text((x0+i*2*cw+cw, y0+20), h, fill="white", font=ft, anchor="mm")
    y0 += 40
    rec = data["rows"][-21:]
    for r in range(21):
        vals = rec[r]["vals"] if r < len(rec) else []
        digs = [ch for idx in range(6) for ch in ((list(vals[idx])+["",""])[:2] if idx < len(vals) else ["",""])]
        for c in range(12): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=2); d.text((x0+c*cw+cw//2, y0+rh//2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
    d.rectangle([x0, y0+8, x0+12*cw, y0+48], fill="white", outline="black", width=2); d.text((W//2, y0+28), "UAE 2D", fill="#004D25", font=ft, anchor="mm")
    return to_buf(img)

def draw_uae_6time(data):
    cw, rh = 34, 24
    tw = 4 * cw
    W, H = tw + 260, 16*rh + 110
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); fn = font(15)
    x0, y0 = 12, 12
    d.rectangle([x0, y0, x0+tw, y0+26], fill="white", outline="black", width=1); d.text((x0+tw//2, y0+13), "UAE 2D", fill="#004D25", font=fn, anchor="mm"); y0 += 26
    d.rectangle([x0, y0, x0+tw, y0+24], fill="#004D25", outline="black", width=1); d.text((x0+tw//2, y0+12), "6 TIME", fill="white", font=fn, anchor="mm"); y0 += 24
    rec = data["rows"][-5:]
    for r in range(5):
        vals = rec[r]["vals"] if r < len(rec) else [""]*6
        for br in range(3):
            digs = ((list(vals[br*2])+["",""])[:2]) + ((list(vals[br*2+1])+["",""])[:2])
            for c in range(4): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=1); d.text((x0+c*cw+cw//2, y0+rh//2), digs[c], fill="black", font=fn, anchor="mm")
            y0 += rh
        y0 += 5
    for c in range(4): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=1)
    return to_buf(img)

def draw_uae_pair(cols, idxs, data):
    cw, rh = 34, 24
    tw = 4 * cw
    W, H = tw + 260, 18*rh + 80
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img); fn = font(15)
    x0, y0 = 12, 12
    d.rectangle([x0, y0, x0+tw, y0+26], fill="white", outline="black", width=1); d.text((x0+tw//2, y0+13), "UAE 2D", fill="#004D25", font=fn, anchor="mm"); y0 += 26
    for i, h in enumerate(cols):
        d.rectangle([x0+i*2*cw, y0, x0+(i+1)*2*cw, y0+24], fill="#004D25", outline="black", width=1); d.text((x0+i*2*cw+cw, y0+12), h, fill="white", font=fn, anchor="mm")
    y0 += 24
    rec = data["rows"][-17:]
    for r in range(18):
        vals = rec[r]["vals"] if r < len(rec) else []
        digs = [ch for idx in idxs for ch in ((list(vals[idx])+["",""])[:2] if idx < len(vals) else ["",""])]
        for c in range(4): d.rectangle([x0+c*cw, y0, x0+(c+1)*cw, y0+rh], fill="white", outline="black", width=1); d.text((x0+c*cw+cw//2, y0+rh//2), digs[c], fill="black", font=fn, anchor="mm")
        y0 += rh
    return to_buf(img)

def build_app(tok):
    app = Application.builder().token(tok).build()
    async def send_all(u: Update):
        data = load_data()
        imgs = [draw_uae_cal(data), draw_uae_big(data), draw_uae_6time(data)] + [draw_uae_pair(c, i, data) for c, i in [(["9:30","11:30"],[0,1]),(["1:30","3:30"],[2,3]),(["5:30","7:30"],[4,5]),(["9:30","3:30"],[0,3])]]
        media = []
        for im in imgs:
            im.seek(0)
            media.append(InputMediaPhoto(im))
        await u.message.reply_media_group(media)
        if UAE_CHANNEL:
            for im in imgs: im.seek(0)
            await app.bot.send_media_group(UAE_CHANNEL, [InputMediaPhoto(im, caption="🇦🇪 UAE 2D RESULT 🇦🇪") for im in imgs])

    async def cmd_date(u: Update, c: ContextTypes.DEFAULT_TYPE):
        txt, data = (u.message.text or "").strip(), load_data()
        if mat := re.search(r'(\d{1,2}\.\d{1,2}\.20\d{2})', txt):
            dt = mat.group(1)
            if f := next((r for r in data["rows"] if r["date"] == dt), None): f["vals"] = [""]*6
            else: data["rows"].append({"date": dt, "vals": [""]*6})
            save_data(data); await u.message.reply_text(f"📅 ရက်စွဲ {dt} သတ်မှတ်ပြီးပါပြီ။\nထွက်ဂဏန်း ရိုက်ထည့်နိုင်ပါပြီ။")

    async def on_msg(u: Update, c: ContextTypes.DEFAULT_TYPE):
        try:
            txt, data = (u.message.text or "").strip(), load_data()
            if mat := re.match(r'^(\d{1,2}\.\d{1,2}\.20\d{2})\s*(.*)$', txt):
                dt, nums = mat.group(1), (re.findall(r'\d{2}', mat.group(2)) + [""]*6)[:6]
                if f := next((r for r in data["rows"] if r["date"] == dt), None): f["vals"] = nums
                else: data["rows"].append({"date": dt, "vals": nums})
                save_data(data); await send_all(u); return
            if (nums := re.findall(r'\d{2}', txt)) and data["rows"]:
                vals = data["rows"][-1]["vals"]
                for n in nums:
                    if "" in vals: vals[vals.index("")] = n
                save_data(data); await send_all(u)
        except Exception as e:
            await u.message.reply_text(f"⚠️ Error: {e}")

    async def cmd_clear(u: Update, c: ContextTypes.DEFAULT_TYPE):
        if os.path.exists("uae_data.json"): os.remove("uae_data.json")
        await u.message.reply_text("🔄 26.12.2026 မှ ပြန်စပြီးပါပြီ။ /show နှိပ်ကြည့်ပါ။")

    async def cmd_show(u: Update, c: ContextTypes.DEFAULT_TYPE): await send_all(u)
    app.add_handler(CommandHandler("show", cmd_show))
    app.add_handler(CommandHandler("date", cmd_date))
    app.add_handler(CommandHandler("clear", cmd_clear))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_msg))
    return app

async def main():
    threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), KeepAlive).serve_forever(), daemon=True).start()
    app = build_app(UAE_BOT_TOKEN)
    await app.initialize(); await app.start(); await app.updater.start_polling(drop_pending_updates=True)
    print("UAE Calendar Bot Started...", flush=True)
    while True: await asyncio.sleep(3600)

if __name__ == "__main__": asyncio.run(main())

