# modules/surdurulebilirlik/entity_routes.py

from flask import Blueprint, jsonify
import pymysql
from config import db_config

entity_bp = Blueprint("entity_bp", __name__)

@entity_bp.route('/api/entityler', methods=['GET'])
def get_entityler():
    connection = pymysql.connect(**db_config)
    try:
        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute("SELECT id, isim FROM entityler")
            entityler = cursor.fetchall()
        return jsonify(entityler)
    finally:
        connection.close()
