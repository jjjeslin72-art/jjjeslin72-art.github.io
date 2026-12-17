"""produtos.json → catalogo.pdf (A4, capa + 4 produtos por página).
Uso: python3 gerar_pdf.py [pasta]   (padrão: a pasta deste arquivo)"""
import json, os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

BR = (0.18, 0.11, 0.08)
EM = (0.06, 0.56, 0.42)
MUTE = (0.43, 0.38, 0.35)


def brl(v):
    s = f"{float(v or 0):,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


def fit(c, img_path, x, y, w, h):
    """Desenha a foto cortada para preencher w×h (como object-fit: cover)."""
    try:
        im = ImageReader(img_path)
    except Exception:
        c.setFillColorRGB(0.95, 0.94, 0.92); c.rect(x, y, w, h, fill=1, stroke=0); return
    iw, ih = im.getSize()
    s = max(w / iw, h / ih)
    dw, dh = iw * s, ih * s
    c.saveState()
    p = c.beginPath(); p.roundRect(x, y, w, h, 3 * mm); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(im, x + (w - dw) / 2, y + h - dh, dw, dh)  # topo alinhado (não corta a cabeça)
    c.restoreState()


def main(base):
    d = json.load(open(os.path.join(base, "produtos.json"), encoding="utf-8"))
    cfg, ps = d.get("config", {}), d.get("produtos", [])
    W, H = A4
    c = canvas.Canvas(os.path.join(base, "catalogo.pdf"), pagesize=A4)
    c.setTitle("CLICK · Catálogo Atacado")

    # capa
    c.setFillColorRGB(*BR); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 54); c.drawString(20 * mm, H - 70 * mm, "CLICK")
    c.setFont("Helvetica", 22); c.drawString(20 * mm, H - 85 * mm, "Catálogo Atacado")
    c.setFont("Helvetica", 13); c.drawString(20 * mm, H - 95 * mm, "Moda feminina · Bom Retiro – São Paulo")
    y = 90 * mm
    for k, lab in [("minimo", "Pedido mínimo"), ("pagamento", "Pagamento"), ("envio", "Envio"),
                   ("whatsapp", "WhatsApp"), ("endereco", "Endereço"), ("cnpj", "")]:
        v = cfg.get(k)
        if not v: continue
        c.setFont("Helvetica-Bold", 12); c.drawString(20 * mm, y, (lab + ": ") if lab else "")
        c.setFont("Helvetica", 12); c.drawString(55 * mm if lab else 20 * mm, y, str(v))
        y -= 8 * mm
    c.setFont("Helvetica", 11); c.drawString(20 * mm, 20 * mm, "Instagram @modas.click_  ·  jjjeslin72-art.github.io/catalogo")
    c.showPage()

    # produtos: 2×2 por página
    m, gap = 14 * mm, 8 * mm
    cw = (W - 2 * m - gap) / 2
    ch = (H - 2 * m - gap - 10 * mm) / 2
    for i, p in enumerate(ps):
        k = i % 4
        if k == 0 and i:
            c.showPage()
        if k == 0:
            c.setFillColorRGB(*BR); c.setFont("Helvetica-Bold", 11)
            c.drawString(m, H - m + 2 * mm, "CLICK · Catálogo Atacado")
            c.setFillColorRGB(*MUTE); c.setFont("Helvetica", 9)
            c.drawRightString(W - m, H - m + 2 * mm, f"WhatsApp {cfg.get('whatsapp', '')}")
        col, row = k % 2, k // 2
        x = m + col * (cw + gap)
        top = H - m - 6 * mm - row * (ch + gap)
        ph = ch - 26 * mm
        foto = (p.get("fotos") or [None])[0]
        if foto:
            fit(c, os.path.join(base, foto), x, top - ph, cw, ph)
        c.setFillColorRGB(*BR); c.setFont("Helvetica-Bold", 11)
        c.drawString(x, top - ph - 6 * mm, f"Ref. {p.get('ref', '')} · {p.get('nome', '')}"[:60])
        pecas = p.get("pecas") or []
        c.setFillColorRGB(*EM); c.setFont("Helvetica-Bold", 13)
        c.drawString(x, top - ph - 12 * mm, ("Conjunto " if len(pecas) > 1 else "") + brl(p.get("preco")))
        c.setFillColorRGB(*MUTE); c.setFont("Helvetica", 9)
        if len(pecas) > 1:
            c.drawString(x, top - ph - 16.5 * mm, ("Avulsas: " + " · ".join(f"{q['n']} {brl(q['p'])}" for q in pecas))[:90])
        cores = ", ".join(cc.get("nome", "") for cc in p.get("cores", []))
        info = " · ".join(t for t in [p.get("tecido"), p.get("tamanhos"), cores] if t)
        c.drawString(x, top - ph - 20.5 * mm, info[:80])
    c.showPage()
    c.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
