import json, os, html
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sites import SITES, LINKS, PIXEL
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "dist")
T = open(os.path.join(ROOT, "template.html"), encoding="utf-8").read()
TPL = {"template.html": T}
WA = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4A9.8 9.8 0 1 1 12 21.8zm0-21.6A11.8 11.8 0 0 0 1.9 18L.2 24l6.2-1.6A11.8 11.8 0 1 0 12 .2z"/></svg>'
ART = {"gol": "um Gol, Saveiro ou Voyage", "civic": "um Civic", "strada": "uma Strada ou Toro", "onix": "um Onix ou Prisma", "hb20": "um HB20", "hilux": "uma Hilux ou SW4", "corolla": "um Corolla", "renegade": "um Renegade ou Compass", "som": "som automotivo"}
SHARE = {
 "gol": "Achei um grupo grátis de ofertas de peças e acessórios pra Gol, Saveiro e Voyage 👇",
 "civic": "Achei um grupo grátis de ofertas de peças e acessórios pra Civic 👇",
 "strada": "Achei um grupo grátis de ofertas de peças e acessórios pra Strada e Toro 👇",
 "onix": "Achei um grupo grátis de ofertas de peças e acessórios pra Onix e Prisma 👇",
 "hb20": "Achei um grupo grátis de ofertas de peças e acessórios pra HB20 e HB20S 👇",
 "hilux": "Achei um grupo grátis de ofertas de peças e acessórios pra Hilux e SW4 👇",
 "corolla": "Achei um grupo grátis de ofertas de peças e acessórios pra Corolla 👇",
 "renegade": "Achei um grupo grátis de ofertas de peças e acessórios pra Renegade e Compass 👇",
 "som": "Achei um grupo grátis de ofertas de som automotivo (Taramps, Stetsom, JBL, Pioneer) 👇",
}
F_BLACK = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat-Italic[wght].ttf"
F_INTER = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"


def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def og_image(key, s, logo, dst):
    W, H = 1200, 630
    bg = Image.new("RGB", (W, H), hexrgb(s["bg"]))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    d.ellipse((620, 40, 1220, 640), fill=hexrgb(s["accent"]) + (120,))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    bg.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(bg)
    for i in range(-200, W, 48):
        d.line([(i, H), (i + 120, int(H * .62))], fill=(255, 255, 255, 10) and tuple(min(255, c + 8) for c in hexrgb(s["bg"])), width=2)
    ft = Image.open(os.path.join(ROOT, "src", "fotos", key + ".webp")).convert("RGB")
    fh = 630; fw2 = round(ft.width * fh / ft.height); ft = ft.resize((fw2, fh), Image.LANCZOS)
    x0 = max(0, (fw2 - 640) // 2); ft = ft.crop((x0, 0, x0 + 640, fh))
    mask = Image.linear_gradient("L").rotate(90).resize((640, fh)); mask = mask.point(lambda v: min(255, v * 3))
    bg.paste(ft, (560, 0), mask)
    lg = logo.resize((210, 210), Image.LANCZOS)
    bg.paste(lg, (965, 405), lg)
    acc = hexrgb(s["accent"])
    bf = font(F_INTER, 21); bw = int(bf.getlength("GRUPO GRÁTIS NO WHATSAPP"))
    d.rounded_rectangle((60, 70, 60 + bw + 36, 70 + 46), 10, fill=acc)
    d.text((78, 80), "GRUPO GRÁTIS NO WHATSAPP", font=font(F_INTER, 21), fill=hexrgb(s["onaccent"]))
    big = font(F_BLACK, 66, 900)
    y = 150
    for line in ["ACHADINHOS", s["curto"].upper() if font(F_BLACK, 66, 900).getlength(s["curto"].upper()) <= 560 else s["curto"].upper().replace(", ", ",\n").replace(" & ", " &\n", 1 if "," not in s["curto"] else 0)]:
        for l in line.split("\n"):
            size = 66
            while big.getlength(l) > 560 and size > 36:
                size -= 2; big = font(F_BLACK, size, 900)
            d.text((60, y), l, font=big, fill=(255, 255, 255) if l == "ACHADINHOS" else acc)
            y += size + 10
            big = font(F_BLACK, 66, 900)
    sm = font(F_INTER, 27)
    y += 18
    for l in s.get("og_linhas", ["Peças, acessórios e cupons", "do Mercado Livre todo dia"]):
        d.text((60, y), l, font=sm, fill=(205, 210, 218)); y += 38
    d.text((60, 560), "Oferta do Rafa · " + s["sub"] + ".ofertadorafa.com.br", font=font(F_INTER, 22), fill=(150, 156, 166))
    bg.save(dst, "JPEG", quality=86, progressive=True)


def main():
    logos = {k: Image.open(os.path.join(ROOT, "src", k + ".png")).convert("RGBA") for k in SITES}
    for key, s in SITES.items():
        d = os.path.join(OUT, key); a = os.path.join(d, "assets"); os.makedirs(a, exist_ok=True)
        logo = logos[key]
        logo.resize((560, 560), Image.LANCZOS).save(os.path.join(a, "logo.webp"), "WEBP", quality=88, method=6)
        logo.resize((192, 192), Image.LANCZOS).save(os.path.join(a, "icon-192.png"))
        og_image(key, s, logo, os.path.join(a, "og.jpg"))
        outros = []
        for k2, s2 in SITES.items():
            if k2 == key or s2.get("rede") is False: continue
            logos[k2].resize((104, 104), Image.LANCZOS).save(os.path.join(a, f"outro-{k2}.webp"), "WEBP", quality=85)
            outros.append(f'<a class="outro" href="https://{s2["sub"]}.ofertadorafa.com.br/"><img src="assets/outro-{k2}.webp" width="52" height="52" alt="" loading="lazy"><b>{html.escape(s2["curto"])}<small>Grupo de ofertas {html.escape(s2["marca"])}</small></b></a>')
        pil = "".join(f'<div class="pilar reveal"><div class="ic">{i}</div><div><h3>{t}</h3><p>{p}</p></div></div>' for i, t, p in s["pilares"])
        cats = "".join(f'<div class="cat reveal"><div class="ic">{i}</div><h3>{t}</h3><ul>' + "".join(f"<li>{x}</li>" for x in items) + "</ul></div>" for i, t, items in s["cats"])
        link = LINKS.get(key, "")
        cena = s.get("cena")
        foto = Image.open(os.path.join(ROOT, "src", "fotos", (cena or key) + ".webp")).convert("RGB")
        fw, fh = foto.size
        nf = "cena" if cena else "carro"  # nome novo quando muda a foto (cache de 7 dias no Caddy)
        foto.save(os.path.join(a, nf + ".webp"), "WEBP", quality=80, method=6)
        foto.resize((720, round(fh * 720 / fw)), Image.LANCZOS).save(os.path.join(a, nf + "-720.webp"), "WEBP", quality=78, method=6)
        alt = {"gol": "Gol, Saveiro e Voyage", "civic": "Honda Civic", "strada": "Fiat Strada e Toro", "onix": "Chevrolet Onix e Prisma", "hb20": "Hyundai HB20 e HB20S", "hilux": "Toyota Hilux e SW4", "corolla": "Toyota Corolla", "renegade": "Jeep Renegade e Compass", "som": "Módulo Taramps TS 400x4, módulo Stetsom IR 400.4, rádio Pioneer MVH-145BR e alto-falantes JBL"}[key]
        figs = [f'<figure class="ph"><img src="assets/{nf}.webp" srcset="assets/{nf}-720.webp 720w, assets/{nf}.webp {fw}w" sizes="(max-width: 899px) 100vw, 1120px" width="{fw}" height="{fh}" alt="{alt}" fetchpriority="high"></figure>']
        pixel = ""
        px = PIXEL.get(key, "")
        if px:
            pixel = ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
                     "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];"
                     "s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
                     f"fbq('init','{px}');fbq('track','PageView');</script>"
                     f'<noscript><img height="1" width="1" style="display:none" src="https://www.facebook.com/tr?id={px}&ev=PageView&noscript=1" alt=""></noscript>')
        dados = {"modelos": s["modelos"], "cats": [[i, t, it] for i, t, it in s["cats"]], "share": SHARE[key]}
        rep = {
            "NOME": s["nome"], "NOME_UP": s["nome"].upper(), "CURTO": s["curto"], "SUB": s["sub"], "EMOJI": s["emoji"],
            "BG": s["bg"], "BG2": s["bg2"], "ACCENT": s["accent"], "ACCENT2": s["accent2"], "ONACCENT": s["onaccent"],
            "TITULO": s["titulo"], "SUB_TXT": s["sub_txt"], "CARRO": s["carro"], "CARRO_CURTO": "seu carro", "CARRO_ART": ART[key],
            "PILARES": pil, "CATS": cats, "OUTROS": "".join(outros),
            "EX_PROD": s["exemplo"][0], "EX_ICON": s["cats"][0][0], "EX_COMP": s["exemplo"][1], "EX_DE": s["exemplo"][2], "EX_POR": s["exemplo"][3],
            "FAQ_Q": s["faq_extra"][0], "FAQ_A": s["faq_extra"][1], "OFICIAL": s["oficial"],
            "LINK": html.escape(link or "#"), "LINK_JSON": json.dumps(link), "SUB_JSON": json.dumps(key),
            "DADOS_JSON": json.dumps(dados, ensure_ascii=False), "WA_SVG_JSON": json.dumps(WA), "WA_SVG": WA,
            "PIXEL_HEAD": pixel, "FOTOS_HTML": "".join(figs), "DUO_CLASS": "", "HERO_CLASS": " hero-cena" if cena else "", "HERO_STYLE": f' style="--cena:{fh/fw:.4f}"' if cena else "", "FOTO1": nf + "-720.webp",
        }
        ofertas = ""
        for img, tp, nome, preco in s.get("ofertas", []):
            Image.open(os.path.join(ROOT, "src", key, img)).save(os.path.join(a, img), "WEBP", quality=82, method=6)
            ofertas += f'<article class="of reveal"><img src="assets/{img}" width="400" height="400" alt="{html.escape(nome)}" loading="lazy" decoding="async"><div><span class="tp">{html.escape(tp)}</span><h3>{html.escape(nome)}</h3><span class="pr">{preco}</span><small>visto em {s.get("ofertas_data", "")}</small></div></article>'
        rep.update({"OFERTAS": ofertas, "OFERTAS_DATA": s.get("ofertas_data", ""), "EX_IMG": s["ofertas"][0][0] if s.get("ofertas") else ""})
        out = TPL.get(s.get("template", "template.html")) or open(os.path.join(ROOT, s["template"]), encoding="utf-8").read()
        for k, v in rep.items():
            out = out.replace("%%" + k + "%%", v)
        assert "%%" not in out, [l for l in out.split("\n") if "%%" in l][:3]
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(out)
        open(os.path.join(d, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n")
    print("ok", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
