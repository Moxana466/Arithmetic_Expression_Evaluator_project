import sqlite3
import json
import os

class DatabaseHelper:
    def __init__(self, db_path):
        self.db_path = db_path
        # Ensure directories exist
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    expression TEXT NOT NULL,
                    result TEXT,
                    tokens_json TEXT,
                    ast_json TEXT,
                    postfix TEXT,
                    prefix TEXT,
                    tac_json TEXT,
                    quadruples_json TEXT,
                    triples_json TEXT,
                    optimizations_json TEXT,
                    symbol_table_json TEXT,
                    performance_json TEXT,
                    complexity_json TEXT,
                    steps_json TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def save_compilation(self, data):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO history (
                    expression, result, tokens_json, ast_json, postfix, prefix,
                    tac_json, quadruples_json, triples_json, optimizations_json,
                    symbol_table_json, performance_json, complexity_json, steps_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data['expression'],
                str(data.get('result', '')),
                json.dumps(data.get('tokens', [])),
                json.dumps(data.get('ast', {})),
                data.get('postfix', ''),
                data.get('prefix', ''),
                json.dumps(data.get('tac', [])),
                json.dumps(data.get('quadruples', [])),
                json.dumps(data.get('triples', [])),
                json.dumps(data.get('optimizations', [])),
                json.dumps(data.get('symbol_table', [])),
                json.dumps(data.get('performance', {})),
                json.dumps(data.get('complexity', {})),
                json.dumps(data.get('steps', []))
            ))
            conn.commit()
            return cursor.lastrowid

    def get_history(self, limit=30):
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, expression, result, timestamp 
                FROM history 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def get_compilation_by_id(self, item_id):
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM history WHERE id = ?", (item_id,))
            row = cursor.fetchone()
            if row is None:
                return None
            
            d = dict(row)
            # Deserialize JSON columns
            d['tokens'] = json.loads(d['tokens_json'])
            d['ast'] = json.loads(d['ast_json'])
            d['tac'] = json.loads(d['tac_json'])
            d['quadruples'] = json.loads(d['quadruples_json'])
            d['triples'] = json.loads(d['triples_json'])
            d['optimizations'] = json.loads(d['optimizations_json'])
            d['symbol_table'] = json.loads(d['symbol_table_json'])
            d['performance'] = json.loads(d['performance_json'])
            d['complexity'] = json.loads(d['complexity_json'])
            d['steps'] = json.loads(d['steps_json'])
            return d

    def get_dashboard_stats(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total Expressions Compiled
            cursor.execute("SELECT COUNT(*) FROM history")
            total_compiled = cursor.fetchone()[0]

            if total_compiled == 0:
                return {
                    'total_compiled': 0,
                    'avg_complexity': 0,
                    'fastest_compile': 0,
                    'longest_expression': 0
                }

            # Average Complexity (we'll look at height from complexity_json)
            cursor.execute("SELECT complexity_json FROM history")
            complexities = cursor.fetchall()
            heights = []
            for row in complexities:
                if row[0]:
                    try:
                        c_dict = json.loads(row[0])
                        heights.append(c_dict.get('height', 0))
                    except Exception:
                        pass
            avg_complexity = sum(heights) / len(heights) if heights else 0

            # Fastest Compile (from performance_json -> total_time)
            cursor.execute("SELECT performance_json FROM history")
            performances = cursor.fetchall()
            times = []
            for row in performances:
                if row[0]:
                    try:
                        p_dict = json.loads(row[0])
                        times.append(p_dict.get('total_time', 0))
                    except Exception:
                        pass
            fastest_compile = min(times) if times else 0

            # Longest Expression Length
            cursor.execute("SELECT MAX(LENGTH(expression)) FROM history")
            longest_expression = cursor.fetchone()[0] or 0

            return {
                'total_compiled': total_compiled,
                'avg_complexity': round(avg_complexity, 1),
                'fastest_compile': round(fastest_compile, 2),
                'longest_expression': longest_expression
            }

    def clear_history(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM history")
            conn.commit()
            return True
