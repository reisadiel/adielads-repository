"""Gera carrossel 1080x1350 (4:5) em JPEG para o @adiel.ads."""
from PIL import Image, ImageDraw, ImageFont
import os, sys

W, H = 1080, 1350
BG = (248, 246, 241)       # off-white quente
FG = (20, 20, 22)          # quase preto
MUTED = (118, 116, 110)
BODYC = (58, 57, 54)
ACCENT = (198, 255, 74)    # verde-limão, usado como marca-texto atrás de números/destaques
M = 96

TITLE = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
BODY = "/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"


def body(size, wght=400):
    f = ImageFont.truetype(BODY, size)
    try:
        f.set_variation_by_axes([min(max(size / 2, 9), 40), wght])
    except Exception:
        pass
    return f


def title(size):
    return ImageFont.truetype(TITLE, size)


def wrap(draw, text, font, maxw):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w in words:
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=font) <= maxw:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def block(draw, xy, text, font, fill, maxw, lh):
    x, y = xy
    for ln in wrap(draw, text, font, maxw):
        draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def chrome(draw, idx, total):
    f = body(28, 500)
    draw.text((M, 70), "@adiel.ads", font=f, fill=MUTED)
    t = f"{idx:02d}/{total:02d}"
    draw.text((W - M - draw.textlength(t, font=f), 70), t, font=f, fill=MUTED)
    if idx < total:
        a = "arrasta →"
        draw.text((W - M - draw.textlength(a, font=f), H - 100), a, font=f, fill=MUTED)


def render(slides, outdir):
    os.makedirs(outdir, exist_ok=True)
    total = len(slides)
    paths = []
    for i, s in enumerate(slides, 1):
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        chrome(d, i, total)
        kind = s["kind"]
        if kind == "cover":
            tag = s.get("tag", "TRÁFEGO PAGO")
            tf = body(28, 700)
            tw = d.textlength(tag, font=tf)
            d.rounded_rectangle([M, 290, M + tw + 44, 344], radius=27, fill=ACCENT)
            d.text((M + 22, 300), tag, font=tf, fill=FG)
            y = block(d, (M, 390), s["title"], title(96), FG, W - 2 * M, 112)
            block(d, (M, y + 50), s["sub"], body(40, 400), MUTED, W - 2 * M - 80, 56)
        elif kind == "item":
            nf = title(150)
            bb = d.textbbox((0, 0), s["num"], font=nf)
            d.rectangle([M - 10, 250 + bb[1] + 40, M + bb[2] + 14, 250 + bb[3] + 12], fill=ACCENT)
            d.text((M, 250), s["num"], font=nf, fill=FG)
            y = block(d, (M, 500), s["title"], title(64), FG, W - 2 * M, 78)
            block(d, (M, y + 44), s["text"], body(38, 400), BODYC, W - 2 * M, 56)
        elif kind == "cta":
            d.rectangle([M, 300, M + 90, 314], fill=ACCENT)
            y = block(d, (M, 360), s["title"], title(80), FG, W - 2 * M, 96)
            block(d, (M, y + 50), s["text"], body(40, 400), MUTED, W - 2 * M, 58)
        p = os.path.join(outdir, f"slide_{i:02d}.jpg")
        img.save(p, "JPEG", quality=92, optimize=True)
        paths.append(p)
    return paths
