from flask import Flask, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import os
import json
import pandas as pd
from datetime import datetime
import logging
from database import init_db, insert_player_data, get_all_players, get_player_history, insert_user, get_user_by_username
from processors.football_processor import process_football_row
from processors.basketball_processor import process_basketball_row
from processors.cricket_processor import process_cricket_row

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app, supports_credentials=True, origins=['*'])

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize database on startup
init_db()

# Seed default users if not exist
try:
    if not get_user_by_username('normaluser'):
        insert_user('normaluser', generate_password_hash('password123'), 'normal')
    if not get_user_by_username('coach'):
        insert_user('coach', generate_password_hash('password123'), 'owner')
    logger.info('Default users seeded')
except Exception as e:
    logger.error(f'Error seeding users: {e}')

@app.route('/api/', methods=['GET'])
def health_check():
    return jsonify({"message": "Backend running successfully!"}), 200

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = get_user_by_username(username)
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    if not check_password_hash(user['password_hash'], password):
        return jsonify({"error": "Invalid credentials"}), 401

    return jsonify({
        "success": True,
        "user": {
            "username": user["username"],
            "role": user["role"]
        }
    }), 200






@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"success": True}), 200

@app.route('/api/analyze_player', methods=['POST'])
def analyze_player():
    try:
        data = request.json
        sport = data.get('sport', '').strip().lower()
        player_data = data.get('player_data', {})
        
        if not sport or not player_data:
            return jsonify({"error": "Missing sport or player_data"}), 400
        
        # Process based on sport
        if sport == 'football':
            result = process_football_row(player_data)
        elif sport == 'basketball':
            result = process_basketball_row(player_data)
        elif sport == 'cricket':
            result = process_cricket_row(player_data)
        else:
            return jsonify({"error": f"Unsupported sport: {sport}"}), 400
        
        if 'error' in result:
            return jsonify(result), 400
        
        # Save to database
        player_name = player_data.get('player_name', 'Unknown')
        team = player_data.get('team', 'Unknown')
        
        insert_player_data(
            name=player_name,
            team=team,
            sport=sport,
            raw_stats_json=json.dumps(player_data),
            relevance=result['relevance'],
            contribution=result['contribution'],
            consistency=result['consistency'],
            combined_score=result['combined'],
            performance_level=result['category']
        )
        
        return jsonify({
            "success": True,
            "player": {
                "name": player_name,
                "team": team,
                "sport": sport
            },
            "kpis": {
                "relevance": round(result['relevance'], 2),
                "contribution": round(result['contribution'], 2),
                "consistency": round(result['consistency'], 2),
                "combined": round(result['combined'], 2),
                "category": result['category']
            },
            "saved": True
        }), 200
        
    except Exception as e:
        logger.error(f'Analyze player error: {e}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/upload_file', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400
        
        file = request.files['file']
        sport = request.form.get('sport', '').strip().lower()


        
        if not sport:
            return jsonify({"error": "Sport not specified"}), 400
        
        if file.filename == '':
            return jsonify({"error": "Empty filename"}), 400
        
        if not file.filename.lower().endswith('.csv'):
            return jsonify({"error": "Only CSV files allowed"}), 400
        
        required_columns = {
            'football': {'player_name', 'team', 'minutes', 'goals', 'assists', 'shots', 'shots_on_target', 'pass_accuracy', 'key_passes', 'tackles', 'interceptions', 'dribbles', 'xg', 'vo2_max', 'sprint_30m_sec', 'strength_index'},
            'basketball': {'player_name', 'team', 'minutes', 'points', 'assists', 'rebounds', 'steals', 'blocks', 'turnovers', 'three_pointers', 'field_goals_attempted', 'free_throws_attempted', 'vo2_max', 'sprint_30m_sec', 'strength_index'},
            'cricket': {'player_name', 'team', 'runs', 'balls', 'fours', 'sixes', 'strike_rate', 'wickets', 'overs', 'runs_conceded', 'economy', 'maidens', 'catches', 'vo2_max', 'sprint_30m_sec', 'strength_index'},
        }
        if sport not in required_columns:
            return jsonify({"error": f"Unsupported sport: {sport}"}), 400

        # Read and validate CSV
        df = pd.read_csv(file)
        missing_columns = sorted(required_columns[sport] - set(df.columns))
        if missing_columns:
            return jsonify({"error": "Missing required columns: " + ", ".join(missing_columns)}), 400
        
        total = len(df)
        saved = 0
        errors = []
        
        # Process each row
        for idx, row in df.iterrows():
            try:
                player_dict = row.to_dict()

                # CLEAN player name and team (IMPORTANT FIX)
                player_name = str(player_dict.get('player_name', '')).strip()
                team = str(player_dict.get('team', '')).strip()

                if not player_name:
                    player_name = f"Player_{idx}"

                if not team:
                    team = "Unknown"

                # Process based on sport
                if sport == 'football':
                    result = process_football_row(player_dict)
                elif sport == 'cricket':
                    result = process_cricket_row(player_dict)
                elif sport == 'basketball':
                    result = process_basketball_row(player_dict)
                else:
                    errors.append(f"Row {idx}: Unsupported sport")
                    continue

                if 'error' in result:
                    errors.append(f"Row {idx}: {result['error']}")
                    continue

                insert_player_data(
                    name=player_name,
                    team=team,
                    sport=sport.strip().lower(),
                    raw_stats_json=json.dumps(player_dict, allow_nan=False),
                    relevance=result.get('relevance', 0),
                    contribution=result.get('contribution', 0),
                    consistency=result.get('consistency', 0),
                    combined_score=result.get('combined', 0),
                    performance_level=result.get('category', 'Unknown')
                )

                saved += 1

            except Exception as e:
                errors.append(f"Row {idx}: {str(e)}")
    
        return jsonify({
            "success": True,
            "total": total,
            "saved": saved,
            "errors": errors[:100]
        }), 200

    except Exception as e:
        logger.error(f'Upload file error: {e}')
        return jsonify({"error": str(e)}), 500
    


@app.route('/api/view_database', methods=['GET'])
def view_database():
    try:
        sport = request.args.get('sport')
        limit = int(request.args.get('limit', 200))
        
        filters = {}
        if sport:
            filters['sport'] = sport.lower()
        
        players = get_all_players(filters, limit)
        
        return jsonify({
            "success": True,
            "players": players,
            "count": len(players)
        }), 200
        
    except Exception as e:
        logger.error(f'View database error: {e}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/player_history', methods=['GET'])
def player_history():
    try:
        name = request.args.get('name')
        
        if not name:
            return jsonify({"error": "Player name required"}), 400
        
        history = get_player_history(name)
        
        return jsonify({
            "success": True,
            "history": history,
            "count": len(history)
        }), 200
        
    except Exception as e:
        logger.error(f'Player history error: {e}')
        return jsonify({"error": str(e)}), 500

@app.route('/api/dashboard_stats', methods=['GET'])
def dashboard_stats():
    try:
        sport = request.args.get('sport')
        
        filters = {}
        if sport:
            filters['sport'] = sport.lower()
        
        players = get_all_players(filters, limit=1000)
        
        if not players:
            return jsonify({
                "success": True,
                "stats": {
                    "avg_relevance": 0,
                    "avg_contribution": 0,
                    "avg_consistency": 0,
                    "total_players": 0
                }
            }), 200
        
        avg_relevance = sum(p['relevance'] for p in players) / len(players)
        avg_contribution = sum(p['contribution'] for p in players) / len(players)
        avg_consistency = sum(p['consistency'] for p in players) / len(players)
        
        return jsonify({
            "success": True,
            "stats": {
                "avg_relevance": round(avg_relevance, 2),
                "avg_contribution": round(avg_contribution, 2),
                "avg_consistency": round(avg_consistency, 2),
                "total_players": len(players)
            }
        }), 200
        
    except Exception as e:
        logger.error(f'Dashboard stats error: {e}')
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
