from flask import Blueprint, request, jsonify
import pymysql
from config import db_config

kumas_bp = Blueprint("kumas_bp", __name__, url_prefix="/kumaslar")

def get_db_connection():
    return pymysql.connect(**db_config)

@kumas_bp.route("/tedarikci-search", methods=["GET"])
def tedarikci_ara():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify([])

    connection = get_db_connection()
    cursor = connection.cursor(pymysql.cursors.DictCursor)

    query = """
        SELECT tedarikci_id, tedarikci_ismi
        FROM tedarikciler
        WHERE tedarikci_id LIKE %s OR tedarikci_ismi LIKE %s
        LIMIT 10
    """
    like_q = f"%{q}%"
    cursor.execute(query, (like_q, like_q))
    results = cursor.fetchall()

    connection.close()
    return jsonify(results)

