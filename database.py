"""Persistance SQLite pour Clavier d'Or. Aucun paquet externe nécessaire."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / 'clavier_or.db'


def connect():
    con = sqlite3.connect(DB_PATH, timeout=20)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys = ON')
    con.execute('PRAGMA busy_timeout = 20000')
    return con


def initialize():
    with connect() as con:
        con.executescript('''
        CREATE TABLE IF NOT EXISTS players (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL COLLATE NOCASE UNIQUE,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS games (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          player_id INTEGER NOT NULL REFERENCES players(id),
          status TEXT NOT NULL DEFAULT 'in_progress',
          score INTEGER NOT NULL DEFAULT 0,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS answers (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          game_id INTEGER NOT NULL REFERENCES games(id),
          step_key TEXT NOT NULL,
          category TEXT NOT NULL,
          question TEXT NOT NULL,
          selected INTEGER NOT NULL,
          is_correct INTEGER NOT NULL,
          points INTEGER NOT NULL,
          answered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          UNIQUE(game_id, step_key)
        );
        CREATE INDEX IF NOT EXISTS idx_games_player ON games(player_id,status);
        CREATE INDEX IF NOT EXISTS idx_answers_game ON answers(game_id);
        ''')


def start_game(name):
    name = ' '.join(name.strip().split())
    if not (1 <= len(name) <= 50):
        raise ValueError('Le prénom doit contenir entre 1 et 50 caractères.')
    with connect() as con:
        con.execute('INSERT OR IGNORE INTO players(name) VALUES (?)', (name,))
        player_id = con.execute('SELECT id FROM players WHERE name=? COLLATE NOCASE', (name,)).fetchone()['id']
        cur = con.execute('INSERT INTO games(player_id) VALUES (?)', (player_id,))
        return cur.lastrowid


def get_game(game_id):
    with connect() as con:
        return con.execute('''SELECT g.*,p.name FROM games g JOIN players p ON p.id=g.player_id WHERE g.id=?''', (game_id,)).fetchone()


def get_active_games():
    with connect() as con:
        return con.execute('''SELECT g.id,p.name,g.score,g.updated_at,
            (SELECT COUNT(*) FROM answers a WHERE a.game_id=g.id) AS progress
            FROM games g JOIN players p ON p.id=g.player_id
            WHERE g.status='in_progress' ORDER BY g.updated_at DESC, g.id DESC''').fetchall()


def get_answers(game_id):
    with connect() as con:
        return con.execute('SELECT * FROM answers WHERE game_id=? ORDER BY id', (game_id,)).fetchall()


def save_answer(game_id, step_key, category, question, selected, correct_index, points, is_final=False):
    """Une réponse ne peut être comptabilisée qu'une fois, même après actualisation."""
    correct = int(selected == correct_index)
    earned = points if correct else 0
    with connect() as con:
        con.execute('BEGIN IMMEDIATE')
        game = con.execute('SELECT status FROM games WHERE id=?', (game_id,)).fetchone()
        if game is None or game['status'] != 'in_progress':
            return False
        previous = con.execute('SELECT 1 FROM answers WHERE game_id=? AND step_key=?', (game_id, step_key)).fetchone()
        if previous:
            return False
        con.execute('''INSERT INTO answers(game_id,step_key,category,question,selected,is_correct,points)
                       VALUES (?,?,?,?,?,?,?)''', (game_id,step_key,category,question,selected,correct,earned))
        con.execute('''UPDATE games SET score=score+?,status=?,updated_at=CURRENT_TIMESTAMP WHERE id=?''',
                    (earned, 'completed' if is_final else 'in_progress', game_id))
        return True


def leaderboard():
    with connect() as con:
        return con.execute('''SELECT p.name,g.score,g.created_at,g.id FROM games g
           JOIN players p ON p.id=g.player_id WHERE g.status='completed'
           ORDER BY g.score DESC,g.updated_at ASC,g.id ASC LIMIT 30''').fetchall()


def history():
    with connect() as con:
        return con.execute('''SELECT p.name,g.score,g.status,g.created_at,g.id,
          (SELECT COUNT(*) FROM answers a WHERE a.game_id=g.id) AS answered
          FROM games g JOIN players p ON p.id=g.player_id
          ORDER BY g.id DESC LIMIT 50''').fetchall()
