"""Post estilo tweet 1080x1350 (4:5), tema claro.
uso: python3 tweet.py "frase" saida.jpg [avatar.jpg] [nome]"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1080, 1350
BG = (248, 246, 241)
FG = (20, 20, 22)
MUTED = (118, 116, 110)
ACCENT = (198, 255, 74)
BODY = "/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"


def font(size, wght):
    f = ImageFont.truetype(BODY, size)
    try:
        f.set_variation_by_axes([min(max(size / 2, 9), 40), wght])
    except Exception:
        pass
    return f


def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return out


def avatar(path, size, initials="A"):
    if path:
        im = ImageOps.fit(Image.open(path).convert("RGB"), (size, size))
    else:
        im = Image.new("RGB", (size, size), ACCENT)
        d = ImageDraw.Draw(im)
        f = font(int(size * 0.5), 700)
        tw = d.textlength(initials, font=f)
        d.text(((size - tw) / 2, size * 0.2), initials, font=f, fill=FG)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, size * 4, size * 4], fill=255)
    return im, mask.resize((size, size), Image.LANCZOS)


def make(text, out, avatar_path=None, name="Adiel", handle="@adiel.ads"):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    M = 100
    maxw = W - 2 * M
    # escolhe o maior tamanho de fonte que cabe
    for size in (72, 66, 60, 54, 48, 44):
        f = font(size, 500)
        lines = wrap(d, text, f, maxw)
        lh = int(size * 1.32)
        if len(lines) * lh <= 640:
            break
    av = 132
    block_h = av + 56 + len(lines) * lh
    y0 = (H - block_h) // 2 - 20
    im, mask = avatar(avatar_path, av)
    img.paste(im, (M, y0), mask)
    d.text((M + av + 32, y0 + 22), name, font=font(44, 700), fill=FG)
    d.text((M + av + 32, y0 + 76), handle, font=font(36, 400), fill=MUTED)
    y = y0 + av + 56
    for ln in lines:
        d.text((M, y), ln, font=f, fill=FG)
        y += lh
    # linha de grifo sutil sob o bloco
    d.rectangle([M, y + 40, M + 90, y + 52], fill=ACCENT)
    img.save(out, "JPEG", quality=92, optimize=True)


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2],
         sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] else None,
         sys.argv[4] if len(sys.argv) > 4 else "Adiel")
