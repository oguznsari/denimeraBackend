from flask import Blueprint, jsonify
import pymysql
from config import db_config

rapor_detay_bp = Blueprint("rapor_detay_bp", __name__)

def get_db_connection():
    return pymysql.connect(**db_config)

@rapor_detay_bp.route("/rapor_detay/<rapor_id>")
def rapor_detay(rapor_id):
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    # 1. GENEL RAPOR BİLGİLERİ
    cursor.execute("""
        SELECT denetim_adi, tarih, kullanici, entity, rapor_id,
               total_score, max_score, score_percent
        FROM denetim_raporlari
        WHERE rapor_id = %s
        LIMIT 1
    """, (rapor_id,))
    genel = cursor.fetchone()
    if not genel:
        cursor.close()
        conn.close()
        return jsonify({"error": "not found"}), 404

    # 2. SORULAR VE CEVAPLAR (yeni düzende!)
    cursor.execute("""
        SELECT
            soru_no, soru_adresi, soru_metin, cevap, katsayi, soru_tipi,
            bulgu, oneri
        FROM denetim_raporlari
        WHERE rapor_id = %s
        ORDER BY soru_no
    """, (rapor_id,))
    sorular = cursor.fetchall()

    result = {
        "genel": genel,
        "sorular": sorular
    }
    cursor.close()
    conn.close()
    return jsonify(result)
