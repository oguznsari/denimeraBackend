from flask import Blueprint, jsonify, request
import pymysql
from config import db_config

model_ekle_bp = Blueprint("model_ekle_bp", __name__, url_prefix="/samples")

def get_db_connection():
    return pymysql.connect(**db_config)

@model_ekle_bp.route("", methods=["POST"])
def yeni_model_ekle():
    data = request.json

    query = """
        INSERT INTO modeller 
        (tur, versiyon, musteri, marka, sezon, renk, kategori, isim, alt_kategori, cinsiyet, musteri_model_id, aciklama, olusturma_tarihi) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
    """
    values = (
        data.get("tur"),
        data.get("versiyon"),
        data.get("musteri"),
        data.get("marka"),
        data.get("sezon"),
        data.get("renk"),
        data.get("kategori"),
        data.get("isim"),
        data.get("alt_kategori"),
        data.get("cinsiyet"),
        data.get("musteri_model_id"),
        
        data.get("aciklama"),
        
    )

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query, values)
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"success": True, "message": "Model başarıyla eklendi"}), 201
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
