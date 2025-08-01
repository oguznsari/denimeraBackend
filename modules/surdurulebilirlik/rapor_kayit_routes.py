# modules/surdurulebilirlik/rapor_kayit_routes.py

from flask import Blueprint, request, jsonify
import pymysql
from config import db_config

rapor_kayit_bp = Blueprint("rapor_kayit_bp", __name__)

@rapor_kayit_bp.route("/denetim_raporu_kaydet", methods=["POST"])
def denetim_raporu_kaydet():
    try:
        data = request.json
        print("Gelen denetim raporu:", data)
        rapor_id = data.get("rapor_id")
        denetim_adi = data.get("denetim_adi")
        entity_id = data.get("entity_id")
        tarih = data.get("tarih")
        kullanici = data.get("kullanici")
        sorular = data.get("sorular", [])

        # Tarih dönüştürme
        from datetime import datetime
        def iso_to_mysql_datetime(iso_string):
            try:
                if iso_string.endswith('Z'):
                    iso_string = iso_string[:-1]
                dt = datetime.fromisoformat(iso_string)
                return dt.strftime('%Y-%m-%d %H:%M:%S')
            except Exception:
                return None
        tarih_mysql = iso_to_mysql_datetime(tarih)

        # Skor hesaplama
        total_score = 0.0
        max_score = 0.0

        for soru in sorular:
            katsayi = soru.get("katsayi") or 0.0
            cevap = soru.get("cevap")
            try:
                katsayi = float(katsayi)
            except:
                katsayi = 0.0

            # Cevap puanı (uygun:1, kismen:0.5, degil:0)
            cevap_puani = None
            if cevap == "uygun":
                cevap_puani = 1.0
            elif cevap == "kismen":
                cevap_puani = 0.5
            elif cevap == "degil":
                cevap_puani = 0.0

            if cevap_puani is None:
                continue

            max_score += katsayi
            total_score += cevap_puani * katsayi

        score_percent = round((total_score / max_score) * 100, 2) if max_score > 0 else 0.0

        # --- Kayıt işlemi ---
        conn = pymysql.connect(**db_config)
        cursor = conn.cursor()

        for soru in sorular:
            cursor.execute("""
                INSERT INTO denetim_raporlari
                (rapor_id, denetim_adi, entity, tarih, kullanici,
                 soru_no, soru_adresi, soru_metin, cevap, katsayi,
                 soru_tipi, bulgu, oneri,
                 total_score, max_score, score_percent)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                rapor_id,
                denetim_adi,
                entity_id,
                tarih_mysql,
                kullanici,
                soru.get("soru_no"),
                soru.get("soru_adresi"),
                soru.get("soru_metin"),
                soru.get("cevap"),
                soru.get("katsayi"),
                soru.get("soru_tipi"),     # <-- YENİ
                soru.get("bulgu"),         # <-- YENİ
                soru.get("oneri"),         # <-- YENİ
                total_score,
                max_score,
                score_percent,
            ))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "ok"})
    except Exception as e:
        print("Denetim raporu kaydetme HATASI:", e)
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "message": str(e)}), 500
