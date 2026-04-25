import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2

app = Flask(__name__)
CORS(app)

SECRET  = os.environ['SECRET_KEY']
DB_URL  = os.environ['DATABASE_URL']

def get_conn():
    return psycopg2.connect(DB_URL)

# 起動時にテーブルを作成
def init_db():
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "CREATE TABLE IF NOT EXISTS store "
                    "(key TEXT PRIMARY KEY, value TEXT)"
                )
    finally:
        conn.close()

def is_authorized():
    return request.args.get('key') == SECRET

@app.route('/api/data', methods=['GET'])
def get_data():
    if not is_authorized():
        return jsonify({'error': 'unauthorized'}), 401
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT value FROM store WHERE key = 'data'")
            row = cur.fetchone()
        return jsonify(json.loads(row[0]) if row else {})
    finally:
        conn.close()

@app.route('/api/data', methods=['POST'])
def save_data():
    if not is_authorized():
        return jsonify({'error': 'unauthorized'}), 401
    data = request.get_json()
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO store (key, value) VALUES ('data', %s) "
                    "ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value",
                    (json.dumps(data),)
                )
        return jsonify({'ok': True})
    finally:
        conn.close()

init_db()
