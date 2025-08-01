# modules/surdurulebilirlik/grafik_routes.py

from flask import Blueprint, jsonify, request
import pymysql
from config import db_config

grafik_bp = Blueprint("grafik_bp", __name__)

@grafik_bp.route('/api/grafik_combo', methods=['GET'])
def grafik_combo():
    mode = request.args.get("mode")  # "entity", "denetim", "grafik"
    conn = pymysql.connect(**db_config)
    try:
        with conn.cursor(pymysql.cursors.DictCursor) as cursor:
            # 1. Entity listesi
            if mode == "entity":
                cursor.execute("SELECT id, isim FROM entityler")
                return jsonify(cursor.fetchall())
            # 2. Denetim listesi
            elif mode == "denetim":
                cursor.execute("SELECT DISTINCT denetim_adi FROM denetim_formu")
                rows = cursor.fetchall()
                denetimler = [row["denetim_adi"] for row in rows if row["denetim_adi"]]
                return jsonify(denetimler)
            # 3. Grafik verisi (skor zaman serisi)
            elif mode == "grafik":
                entity_id = request.args.get("entity_id")
                denetim_adi = request.args.get("denetim_adi")
                if not entity_id or not denetim_adi:
                    return jsonify({"status": "error", "message": "entity_id ve denetim_adi gerekli"}), 400
                cursor.execute("""
                    SELECT r.rapor_id, r.tarih, r.score_percent
                    FROM denetim_raporlari r
                    INNER JOIN (
                        SELECT rapor_id, MIN(id) as min_id
                        FROM denetim_raporlari
                        WHERE entity = %s AND denetim_adi = %s
                        GROUP BY rapor_id
                    ) t ON r.id = t.min_id
                    ORDER BY r.tarih ASC
                """, (entity_id, denetim_adi))
                return jsonify(cursor.fetchall())
            else:
                return jsonify({"status": "error", "message": "Geçersiz mode parametresi!"}), 400
    finally:
        conn.close()
