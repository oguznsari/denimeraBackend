# modules/surdurulebilirlik/rapor_liste_routes.py

from flask import Blueprint, jsonify
import pymysql
from datetime import datetime
from config import db_config

rapor_liste_bp = Blueprint("rapor_liste_bp", __name__)

@rapor_liste_bp.route("/raporlar", methods=["GET"])
def raporlar():
    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor() as cursor:
            # Entity isimleri
            cursor.execute("SELECT id, isim FROM entityler")
            entities = {str(row["id"]): row["isim"] for row in cursor.fetchall()}

            cursor.execute("""
    SELECT
        rapor_id,
        denetim_adi,
        MIN(tarih) AS tarih,
        entity,
        SUM(CASE WHEN soru_tipi='Kritik' AND cevap='degil' THEN 1 ELSE 0 END) AS bulgu_kritik_adet,
        SUM(CASE WHEN soru_tipi='Major'  AND cevap='degil' THEN 1 ELSE 0 END) AS bulgu_major_adet,
        SUM(CASE WHEN soru_tipi='Minor'  AND cevap='degil' THEN 1 ELSE 0 END) AS bulgu_minor_adet,
        MAX(total_score) AS total_score,
        MAX(max_score) AS max_score,
        MAX(score_percent) AS score_percent,
        MIN(id) AS id
    FROM denetim_raporlari
    GROUP BY rapor_id, denetim_adi, entity
    ORDER BY tarih DESC
    LIMIT 500
""")


            raporlar = []
            for row in cursor.fetchall():
                entity_id = str(row["entity"])
                entity_name = entities.get(entity_id, "-")
                try:
                    tarih_str = str(row["tarih"])[:10]
                    tarih_str = datetime.strptime(tarih_str, "%Y-%m-%d").strftime("%d.%m.%Y")
                except:
                    tarih_str = str(row["tarih"])
                raporlar.append({
                    "id": row["id"],
                    "rapor_id": row["rapor_id"],
                    "audit_name": row["denetim_adi"],
                    "entity": entity_name,
                    "date": tarih_str,
                    "bulgu_kritik": row["bulgu_kritik_adet"] or 0,
                    "bulgu_major": row["bulgu_major_adet"] or 0,
                    "bulgu_minor": row["bulgu_minor_adet"] or 0,
                    "total_score": row["total_score"] or 0,
                    "max_score": row["max_score"] or 0,
                    "score_percent": row["score_percent"] or 0,
                })
        return jsonify({"raporlar": raporlar})
    finally:
        connection.close()
