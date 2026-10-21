import sqlite3
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), 'sports_analyzer.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with required tables"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create players table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            team TEXT,
            sport TEXT NOT NULL,
            raw_stats_json TEXT,
            relevance REAL,
            contribution REAL,
            consistency REAL,
            combined_score REAL,
            performance_level TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create indexes for better query performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_sport ON players(sport)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_name ON players(name)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_team ON players(team)')
    
    conn.commit()
    conn.close()
    
    logger.info('Database initialized successfully')

def insert_user(username, password_hash, role):
    """Insert a new user"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
        ''', (username, password_hash, role))
        
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        
        return user_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def get_user_by_username(username):
    """Get user by username"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    row = cursor.fetchone()
    
    conn.close()
    
    if row:
        return dict(row)
    return None

def insert_player_data(name, team, sport, raw_stats_json, relevance, contribution, consistency, combined_score, performance_level):
    """Insert player performance data"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO players (name, team, sport, raw_stats_json, relevance, contribution, consistency, combined_score, performance_level)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, team, sport, raw_stats_json, relevance, contribution, consistency, combined_score, performance_level))
    
    conn.commit()
    player_id = cursor.lastrowid
    conn.close()
    
    return player_id

def get_all_players(filters=None, limit=200):
    """Get all players with optional filters"""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = 'SELECT * FROM players'
    params = []
    
    if filters:
        conditions = []
        if 'sport' in filters:
            conditions.append('sport = ?')
            params.append(filters['sport'])
        if 'team' in filters:
            conditions.append('team = ?')
            params.append(filters['team'])
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
    
    query += ' ORDER BY created_at DESC LIMIT ?'
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    conn.close()
    
    return [dict(row) for row in rows]

def get_player_history(player_name):
    """Get historical data for a specific player"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM players
        WHERE name = ?
        ORDER BY created_at DESC
    ''', (player_name,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_sport_averages(sport):
    """Get average KPIs for a sport"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT 
            AVG(relevance) as avg_relevance,
            AVG(contribution) as avg_contribution,
            AVG(consistency) as avg_consistency
        FROM players
        WHERE sport = ?
    ''', (sport,))
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return {'avg_relevance': 50, 'avg_contribution': 50, 'avg_consistency': 50}
