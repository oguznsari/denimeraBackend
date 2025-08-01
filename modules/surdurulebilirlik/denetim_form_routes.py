from flask import Blueprint, request, jsonify
import pymysql
from config import db_config

denetim_form_bp = Blueprint("denetim_form_bp", __name__)

# 1. Şablon listesi (denetimler)
@denetim_form_bp.route("/denetimler", methods=["GET"])
def get_denetimler():
    try:
        conn = pymysql.connect(**db_config, )
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT denetim_adi FROM denetim_formu")
        rows = cursor.fetchall()
        denetimler = [row["denetim_adi"] for row in rows if row["denetim_adi"]]
        cursor.close()
        conn.close()
        return jsonify(denetimler)
    except Exception as e:
        print("Denetim listesi çekme HATASI:", e)
        return jsonify({"status": "error", "message": str(e)}), 500

# 2. Yeni şablon ekle (denetim-kaydet)
@denetim_form_bp.route("/denetim-kaydet", methods=["POST"])
def denetim_kaydet():
    print("İstek geldi!")
    try:
        data = request.json
        denetim_adi = data.get("denetimAdi")
        groups = data.get("groups", [])
        conn = pymysql.connect(**db_config)
        cursor = conn.cursor()
        for group in groups:
            group_no = group.get("no")
            group_adi = group.get("title")
            for soru in group.get("questions", []):
                soru_no = soru.get("no")
                soru_metin = soru.get("text")
                katsayi_str = soru.get("katsayi")
                soru_tipi = soru.get("soru_tipi")  # <-- EKLENDİ
                try:
                    katsayi = float(katsayi_str) if katsayi_str not in [None, ""] else None
                except:
                    katsayi = None
                cursor.execute(
                    """
                    INSERT INTO denetim_formu
                    (denetim_adi, grup_no, grup_adi, soru_no, soru_metin, katsayi, soru_tipi)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (denetim_adi, group_no, group_adi, soru_no, soru_metin, katsayi, soru_tipi)
                )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"status": "ok"})
    except Exception as e:
        print("Kayıt HATASI:", e)
        return jsonify({"status": "error", "message": str(e)}), 500

# 3. Şablon detay (gruplar ve sorular)
@denetim_form_bp.route("/denetim_detay/<denetim_adi>", methods=["GET"])
def denetim_detay(denetim_adi):
    try:
        conn = pymysql.connect(**db_config, )
        cursor = conn.cursor()
        cursor.execute("""
            SELECT grup_no, grup_adi, soru_no, soru_metin, katsayi, soru_tipi
            FROM denetim_formu
            WHERE denetim_adi = %s
            ORDER BY grup_no, soru_no
        """, (denetim_adi,))
        rows = cursor.fetchall()
        gruplar = {}
        for row in rows:
            gkey = (row["grup_no"], row["grup_adi"])
            if gkey not in gruplar:
                gruplar[gkey] = []
            gruplar[gkey].append({
                "soru_no": row["soru_no"],
                "soru_metin": row["soru_metin"],
                "katsayi": row["katsayi"],
                "soru_tipi": row["soru_tipi"],  # <-- EKLENDİ
            })
        sonuc = [
            {
                "grup_no": gn,
                "grup_adi": ga,
                "sorular": sorulist
            }
            for (gn, ga), sorulist in gruplar.items()
        ]
        cursor.close()
        conn.close()
        return jsonify(sonuc)
    except Exception as e:
        print("Denetim detayları çekme HATASI:", e)
        return jsonify({"status": "error", "message": str(e)}), 500
