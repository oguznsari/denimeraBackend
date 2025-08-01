# modules/surdurulebilirlik/pdf_rapor_routes.py

from flask import Blueprint, send_file
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
import pymysql
from config import db_config

pdf_rapor_bp = Blueprint("pdf_rapor_bp", __name__)

def get_db_connection():
    return pymysql.connect(**db_config)

def grup_puani_hesapla(satirlar):
    total, max_score = 0, 0
    for r in satirlar:
        katsayi = float(r.get("katsayi") or 0)
        cevap = r.get("cevap")
        if cevap == "uygun":
            puan = katsayi
        elif cevap == "kismen":
            puan = katsayi * 0.5
        elif cevap == "degil":
            puan = 0
        else:
            puan = 0
        total += puan
        max_score += katsayi
    yuzde = round((total / max_score) * 100, 2) if max_score > 0 else 0.0
    return total, max_score, yuzde

@pdf_rapor_bp.route("/denimera_rapor_pdf/<rapor_id>")
def denimera_rapor_pdf(rapor_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM denetim_raporlari
        WHERE rapor_id = %s
        ORDER BY soru_adresi
    """, (rapor_id,))
    rows = cursor.fetchall()
    if not rows:
        return "Rapor bulunamadı!", 404

    # Entity adını çek
    entity_id = rows[0].get("entity")
    entity_adi = ""
    if entity_id:
        cursor.execute("SELECT isim FROM entityler WHERE id = %s", (entity_id,))
        ent_row = cursor.fetchone()
        if ent_row:
            entity_adi = ent_row["isim"]
    cursor.close()
    conn.close()

    # Grupları sırala
    gruplar = {}
    for row in rows:
        soru_adresi = row.get("soru_adresi", "")
        grup_no = soru_adresi.split(".")[0] if "." in soru_adresi else soru_adresi
        if grup_no not in gruplar:
            gruplar[grup_no] = []
        gruplar[grup_no].append(row)

    # Bar chart için skorları hazırla (sıralı şekilde)
    grup_skorlari = []
    for grup_no in sorted(gruplar, key=lambda x: int(x) if x.isdigit() else x):
        total, max_score, yuzde = grup_puani_hesapla(gruplar[grup_no])
        grup_skorlari.append({"grup_no": str(grup_no), "yuzde": yuzde, "total": total, "max_score": max_score})

    # PDF OLUŞTUR
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 40

    # BAŞLIK
    c.setFont("Helvetica-Bold", 20)
    c.setFillColor(colors.HexColor("#014264"))
    c.drawCentredString(width / 2, y, "DENIMERA")
    y -= 22

    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, y, "DENETIM RAPORU")
    y -= 25

    # Genel skor
    score_percent = rows[0].get("score_percent", "")
    if score_percent not in ("", None):
        c.setFont("Helvetica-Bold", 12)
        c.setFillColor(colors.HexColor("#222"))
        c.drawString(75, y, f"Score (puan): {score_percent}")
        y -= 18

    # KÜÇÜK BİLGİ KUTUSU
    c.setFont("Helvetica", 11)
    c.setFillColorRGB(0.97, 0.97, 0.97)
    c.roundRect(60, y-46, width-120, 48, 8, fill=1, stroke=0)
    c.setFillColor(colors.black)
    c.drawString(75, y-22, f"Rapor ID: {rows[0]['rapor_id']}")
    c.drawString(75, y-35, f"Denetim: {rows[0]['denetim_adi']}")
    c.drawString(300, y-22, f"Tarih: {str(rows[0]['tarih'])[:19]}")
    c.drawString(300, y-35, f"Denetmen: {rows[0]['kullanici']}")
    c.drawRightString(width-75, y-22, f"Entity: {entity_adi}")
    y -= 66

    # BAR CHART (Gruplara göre skorlar)
    if len(grup_skorlari) > 0:
        c.setFont("Helvetica-Bold", 12)
        c.setFillColor(colors.HexColor("#193852"))
        c.drawString(65, y, "Gruplara Göre Skorlar:")
        y -= 10

        bar_chart_top = y
        bar_width = 28
        bar_gap = 18
        chart_height = 60
        chart_base = bar_chart_top - chart_height
        max_bar = 100  # yüzde olduğu için 100
        chart_left = 65
        en_alttaki_y = chart_base - 30  # En alt etiketten sonra boşluk için

        for idx, g in enumerate(grup_skorlari):
            bar_h = int(chart_height * (g["yuzde"] / max_bar))
            x = chart_left + idx * (bar_width + bar_gap)
            c.setFillColor(colors.HexColor("#60a5fa"))
            c.rect(x, chart_base, bar_width, bar_h, fill=1, stroke=0)
            c.setFont("Helvetica-Bold", 9)
            c.setFillColor(colors.HexColor("#2563eb"))
            c.drawCentredString(x + bar_width/2, chart_base - 12, f"{g['yuzde']:.2f}%")
            c.setFont("Helvetica", 8)
            c.setFillColor(colors.HexColor("#374151"))
            c.drawCentredString(x + bar_width/2, chart_base - 24, f"{g['grup_no']}.G")
            # En altta kalan y'yi bul (etiketler için)
            en_alttaki_y = min(en_alttaki_y, chart_base - 28)
        y = en_alttaki_y - 15

    # Table stilleri
    styles = getSampleStyleSheet()
    cell_style = styles['Normal']
    cell_style.fontName = "Helvetica"
    cell_style.fontSize = 8
    cell_style.leading = 10

    # TABLO BAŞLIKLARI ve GENİŞLİKLERİ
    tablo_headers = ["Soru Adresi", "Soru", "Cevap", "Soru Tipi", "Bulgu", "Öneri"]
    tablo_colWidths = [35, 125, 60, 50, 110, 115]

    for idx, grup_no in enumerate(sorted(gruplar, key=lambda x: int(x) if x.isdigit() else x)):
        satirlar = gruplar[grup_no]
        grup_baslik = f"{grup_no}. Grup"
        grup_total, grup_max, grup_yuzde = grup_puani_hesapla(satirlar)

        c.setFont("Helvetica-Bold", 14)
        c.setFillColor(colors.HexColor("#193852"))
        c.drawString(65, y, grup_baslik)
        c.setFont("Helvetica", 10)
        c.setFillColor(colors.HexColor("#142034"))
        c.drawString(180, y, f"Grup Puanı: {grup_total:.2f} / {grup_max:.2f}  ({grup_yuzde:.2f}%)")
        y -= 20

        # Tablo dataları
        data = [tablo_headers]
        for r in satirlar:
            data.append([
                r.get("soru_adresi", ""),
                Paragraph(r.get("soru_metin", "") or "", cell_style),
                r.get("cevap", ""),
                r.get("soru_tipi", ""),
                Paragraph(r.get("bulgu", "") or "", cell_style),
                Paragraph(r.get("oneri", "") or "", cell_style),
            ])
        table = Table(data, colWidths=tablo_colWidths, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f2f2f2")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#2a2a2a")),
            ("ALIGN", (0, 0), (-1, 0), "CENTER"),
            ("ALIGN", (0, 1), (0, -1), "CENTER"),
            ("ALIGN", (1, 1), (-1, -1), "LEFT"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#e0e0e0")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.HexColor("#f9f9f9")]),
            ("LEFTPADDING", (0,0), (-1,-1), 4),
            ("RIGHTPADDING", (0,0), (-1,-1), 4),
            ("TOPPADDING", (0,0), (-1,-1), 3),
            ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ]))
        table_w, table_h = table.wrap(0, 0)
        if y-table_h < 50:
            c.showPage()
            y = height - 60
        table.drawOn(c, 60, y-table_h)
        y -= table_h + 22

    # Footer
    c.setFont("Helvetica", 8)
    c.setFillColor(colors.HexColor("#7bb7d5"))
    c.drawCentredString(width / 2, 32, "Bu belge Denimera Denetim Sistemi tarafından üretilmiştir.")

    c.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"denimera_rapor_{rapor_id}.pdf",
        mimetype="application/pdf"
    )
