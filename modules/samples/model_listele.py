

from flask import Blueprint, jsonify
import pymysql
from config import db_config

model_listele_bp = Blueprint("model_listele_bp", __name__)

def get_db_connection():
    return pymysql.connect(**db_config)

@model_listele_bp.route("/api/samples", methods=["GET"])
def modelleri_listele():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM modeller ORDER BY model_id DESC")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)
