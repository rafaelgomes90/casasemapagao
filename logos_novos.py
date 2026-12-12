# Gera os selos redondos (logo) e as fotos de capa dos 4 grupos novos a partir dos criativos do Rafael.
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
UP = "/mnt/user-data/uploads"
F_BLACK = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf"
F_INTER = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

# chave: (criativo vertical, faixa y da foto, cor do anel, cor da faixa, cor do texto da faixa, nome na faixa, fundo)
NOVOS = {
    "hb20": ("6e7c523e", (735, 1105), "#18c9d6", "#18c9d6", "#071318", "HB20 & HB20S", "#0b1620"),
    "hilux": ("4940192d", (735, 1095), "#e3a23a", "#e3a23a", "#140d03", "HILUX & SW4", "#120e0a"),
    "corolla": ("01e8fa48", (630, 1085), "#f2c24e", "#f2c24e", "#151006", "COROLLA", "#121214"),
    "renegade": ("0becc140", (720, 1110), "#8bc34a", "#d8c99a", "#14200e", "RENEGADE & COMPASS", "#0e1a12"),
}


def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def foto(key):
    f, (a, b), *_ = NOVOS[key]
    im = Image.open(f"{UP}/{f}-image.png").convert("RGB").crop((0, a, 941, b))
    os.makedirs(f"{ROOT}/src/fotos", exist_ok=True)
    im.save(f"{ROOT}/src/fotos/{key}.webp", "WEBP", quality=88, method=6)
    return im


def selo(key):
    f, faixa_y, anel, faixa, faixa_tx, nome, fundo = NOVOS[key]
    S = 2508  # desenha em 2x e reduz (antialias)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S // 2
    d.ellipse((40, 40, S - 40, S - 40), fill=rgb(anel))
    d.ellipse((120, 120, S - 120, S - 120), fill=(255, 255, 255))
    d.ellipse((150, 150, S - 150, S - 150), fill=rgb(fundo))
    # foto do carro dentro do círculo (metade de cima)
    car = foto(key)
    cw = S - 300
    car = car.resize((cw, round(car.height * cw / car.width)), Image.LANCZOS)
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse((150, 150, S - 150, S - 150), fill=255)
    lay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    y0 = 170
    lay.paste(car, (150, y0))
    # degradê pra baixo, pro texto ler
    g = Image.linear_gradient("L").resize((S, S)).point(lambda v: 255 if v < 150 else max(0, 255 - (v - 150) * 4))
    lay.putalpha(Image.composite(g, Image.new("L", (S, S), 0), m))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    # ACHADINHOS
    big = font(F_BLACK, 330, 900)
    w = big.getlength("ACHADINHOS")
    while w > S - 420:
        big = font(F_BLACK, big.size - 10, 900); w = big.getlength("ACHADINHOS")
    ty = 1300
    d.text((c, ty), "ACHADINHOS", font=big, fill=(255, 255, 255), anchor="mm", stroke_width=26, stroke_fill=(10, 10, 12))
    # faixa com o modelo
    nf = font(F_INTER, 170)
    nw = nf.getlength(nome)
    while nw > S - 640:
        nf = font(F_INTER, nf.size - 8); nw = nf.getlength(nome)
    bx0, bx1 = c - nw / 2 - 90, c + nw / 2 + 90
    by0, by1 = ty + 200, ty + 200 + nf.size + 110
    d.polygon([(bx0 + 40, by0), (bx1 + 40, by0), (bx1 - 40, by1), (bx0 - 40, by1)], fill=rgb(faixa), outline=(10, 10, 12), width=14)
    d.text((c, (by0 + by1) / 2 + 4), nome, font=nf, fill=rgb(faixa_tx), anchor="mm")
    # pílula Oferta do Rafa
    pf = font(F_INTER, 120)
    pw = pf.getlength("Oferta do Rafa")
    py0 = by1 + 130
    d.rounded_rectangle((c - pw / 2 - 70, py0, c + pw / 2 + 70, py0 + 210), 105, fill=(255, 255, 255), outline=rgb(anel), width=16)
    d.text((c, py0 + 105), "Oferta do Rafa", font=pf, fill=(18, 18, 22), anchor="mm")
    im = im.resize((1254, 1254), Image.LANCZOS)
    im.save(f"{ROOT}/src/{key}.png")
    return im


if __name__ == "__main__":
    row = Image.new("RGBA", (1200, 300), (40, 40, 40, 255))
    for i, k in enumerate(NOVOS):
        s = selo(k).resize((300, 300))
        row.paste(s, (i * 300, 0), s)
    row.save("/tmp/logos_novos.png")
    print("ok")
