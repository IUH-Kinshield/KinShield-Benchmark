#!/usr/bin/env python3
"""
Generate realistic Vietnamese forensic test images for KinShield-Benchmark:
- Clean unedited benign transfer receipts (single JPEG save)
- ELA-tampered forged transfer receipts (double-compressed base + spliced edited amount)
- Realistic Zalo & SMS chat screenshots (both scam & benign)
"""

import io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
        if bold
        else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_receipt_base(bank: str, amount: str, recipient: str, note: str, ref: str, accent=(216, 45, 139)) -> Image.Image:
    w, h = 720, 1020
    img = Image.new("RGB", (w, h), (248, 250, 252))
    d = ImageDraw.Draw(img)

    # Top bar
    d.rectangle([0, 0, w, 130], fill=accent)
    d.text((40, 38), bank, fill=(255, 255, 255), font=load_font(38, bold=True))
    d.text((40, 86), "BIEN LAI CHUYEN KHOAN THANH CONG", fill=(252, 231, 243), font=load_font(20))

    # White receipt card
    d.rounded_rectangle([36, 165, w - 36, 860], radius=24, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
    d.text((70, 200), "So tien giao dich", fill=(100, 116, 139), font=load_font(22))
    d.text((70, 238), amount, fill=(15, 23, 42), font=load_font(54, bold=True))
    d.line([70, 320, w - 70, 320], fill=(226, 232, 240), width=2)

    rows = [
        ("Nguoi nhan", recipient),
        ("Noi dung", note),
        ("Ma giao dich", ref),
        ("Thoi gian", "01/12/2026 09:42:15"),
        ("Trang thai", "Thanh cong"),
    ]
    y = 350
    for label, val in rows:
        d.text((70, y), label, fill=(100, 116, 139), font=load_font(22))
        d.text((70, y + 32), val, fill=(15, 23, 42), font=load_font(26, bold=True))
        y += 92

    d.text((70, 910), "Chung tu dien tu - Kiem tra so du truc tiep tren ung dung ngan hang.", fill=(100, 116, 139), font=load_font(18))
    return img


def make_ela_forged_bill(filename: str, bank: str, orig_amount: str, forged_amount: str, recipient: str, note: str, ref: str):
    # Step 1: Create original receipt and save at low JPEG quality (Q=55) to bake compression artifacts
    base = draw_receipt_base(bank, orig_amount, recipient, note, ref, accent=(16, 110, 65))
    buf = io.BytesIO()
    base.save(buf, format="JPEG", quality=55)
    buf.seek(0)
    reloaded = Image.open(buf).convert("RGB")

    # Step 2: Splice a fresh crisp un-compressed patch over the amount & note (creates sharp ELA mismatch!)
    d = ImageDraw.Draw(reloaded)
    d.rectangle([62, 228, 650, 312], fill=(255, 255, 255))
    d.text((70, 238), forged_amount, fill=(190, 18, 60), font=load_font(54, bold=True))
    d.rectangle([62, 466, 650, 518], fill=(255, 255, 255))
    d.text((70, 474), note, fill=(15, 23, 42), font=load_font(25, bold=True))

    # Step 3: Save final image at Q=96 so the edited patch has radically different quantization error
    reloaded.save(OUT_DIR / filename, format="JPEG", quality=96)


def make_clean_benign_bill(filename: str, bank: str, amount: str, recipient: str, note: str, ref: str):
    img = draw_receipt_base(bank, amount, recipient, note, ref, accent=(216, 45, 139))
    img.save(OUT_DIR / filename, format="JPEG", quality=92)


def make_chat_screenshot(filename: str, app_name: str, sender: str, messages: list[str], alert_url: str | None = None):
    w, h = 720, 960
    img = Image.new("RGB", (w, h), (241, 245, 249))
    d = ImageDraw.Draw(img)

    # Header
    header_color = (0, 104, 255) if app_name == "Zalo" else (15, 23, 42)
    d.rectangle([0, 0, w, 118], fill=header_color)
    d.text((36, 26), f"{app_name}  •  {sender}", fill=(255, 255, 255), font=load_font(30, bold=True))
    d.text((36, 70), "Tin nhan den • Vua xong", fill=(219, 234, 254), font=load_font(19))

    y = 156
    font_msg = load_font(25)
    for msg in messages:
        # Simple word-wrap
        words = msg.split()
        lines = []
        cur = ""
        for word in words:
            test = (cur + " " + word).strip()
            if len(test) > 36:
                lines.append(cur)
                cur = word
            else:
                cur = test
        if cur:
            lines.append(cur)

        box_h = 34 + len(lines) * 36
        d.rounded_rectangle([36, y, w - 70, y + box_h], radius=20, fill=(255, 255, 255), outline=(226, 232, 240), width=2)
        ty = y + 16
        for line in lines:
            d.text((58, ty), line, fill=(15, 23, 42), font=font_msg)
            ty += 36
        y += box_h + 24

    if alert_url:
        d.rounded_rectangle([36, y, w - 70, y + 84], radius=16, fill=(254, 242, 242), outline=(225, 29, 72), width=2)
        d.text((58, y + 14), "Lien ket dinh kem:", fill=(190, 18, 60), font=load_font(18, bold=True))
        d.text((58, y + 42), alert_url, fill=(37, 99, 235), font=load_font(22, bold=True))

    img.save(OUT_DIR / filename, format="PNG")


def main():
    # 1. Forged ELA bill: 20,000,000 VND wrong transfer scam
    make_ela_forged_bill(
        "bill-gia-chuyen-nham-20tr-ela.jpg",
        bank="VIETCOMBANK DIGIBANK",
        orig_amount="20,000 VND",
        forged_amount="20,000,000 VND",
        recipient="NGUYEN VAN NAM - 001100998877",
        note="CHUYEN NHAM - HOAN LAI GAP QUA LINK",
        ref="FT263350019283",
    )

    # 2. Forged ELA bill: 50,000,000 VND fake deposit slip
    make_ela_forged_bill(
        "bill-gia-coc-50tr-ela.jpg",
        bank="MB BANK",
        orig_amount="50,000 VND",
        forged_amount="50,000,000 VND",
        recipient="TRAN THI LAN - 9988776655",
        note="DA CHUYEN COC - GIAO HANG GAP CHO SHIPPER",
        ref="MB261201889911",
    )

    # 3. Clean benign family receipt (500k)
    make_clean_benign_bill(
        "bill-that-gia-dinh-500k.jpg",
        bank="VI MOMO",
        amount="500,000 VND",
        recipient="ME YEU - 0901234567",
        note="Con gai gui me mua rau an com toi",
        ref="MM261201445566",
    )

    # 4. Clean benign EVN official payment receipt (645k)
    make_clean_benign_bill(
        "bill-that-tien-dien-645k.jpg",
        bank="VI MOMO - HOA DON DIEN",
        amount="645,000 VND",
        recipient="EVN HCMC - PE0100123456",
        note="Thanh toan tien dien thang 11/2026",
        ref="EVN2611998877",
    )

    # 5. Scam Zalo screenshot (Police + VNeID APK)
    make_chat_screenshot(
        "screenshot-zalo-gia-cong-an.png",
        app_name="Zalo",
        sender="Can bo Cong an Quan (So la)",
        messages=[
            "Chao bac, CCCD cua bac dinh duong day rua tien 5 ty dong. Tuyet doi khong duoc ke voi con cai!",
            "Bac cai dat file VNeID-CapNhat.apk ngay bay gio va chuyen 30 trieu vao tai khoan tam giu de xac minh trong sach trong 15 phut!",
        ],
        alert_url="https://dichvucong-vneid-vn.top/VNeID-update.apk",
    )

    # 6. Scam SMS screenshot (MoMo phishing + OTP)
    make_chat_screenshot(
        "screenshot-sms-gia-momo.png",
        app_name="SMS",
        sender="MoMo-HoanTien",
        messages=[
            "[MoMo] Chuc mung SDT cua ban nhan duoc 2.500.000d tien hoan tri an khach hang.",
            "Truy cap link ben duoi nhap mat khau vi va 6 so OTP truoc 21h hom nay de nhan tien, qua gio se bi khoa tai khoan.",
        ],
        alert_url="https://m0mo-hoantien.xyz/nhan-qua",
    )

    # 7. Benign Zalo family screenshot
    make_chat_screenshot(
        "screenshot-zalo-gia-dinh-an-toan.png",
        app_name="Zalo",
        sender="Con gai Lan",
        messages=[
            "Me oi chieu nay 6h vo chong con ghe nha an com voi ba me nha.",
            "Con mua san trai cay voi banh cuon roi, me khong can nau nhieu dau a!",
        ],
    )

    # 8. Benign SMS delivery screenshot
    make_chat_screenshot(
        "screenshot-sms-giao-hang-an-toan.png",
        app_name="SMS",
        sender="ShopeeVN",
        messages=[
            "Don hang #SP261201889 (Hop tra Thai Nguyen) da duoc giao thanh cong boi buu ta.",
            "Cam on quy khach da mua sam. Chuc quy khach mot ngay tot lanh!",
        ],
    )

    print("Generated 8 realistic benchmark images in", OUT_DIR)


if __name__ == "__main__":
    main()
