"""Prepare the local Sports Performance Analyzer from a clean checkout."""
import argparse
import json
import sqlite3
from pathlib import Path
import pandas as pd

from database import init_db, insert_player_data
from processors.football_processor import process_football_row
from processors.basketball_processor import process_basketball_row
from processors.cricket_processor import process_cricket_row
from train_models import train_football, train_basketball, train_cricket

BASE = Path(__file__).resolve().parent
DB = BASE / 'sports_analyzer.db'

PROCESSORS = {
    'football': process_football_row,
    'basketball': process_basketball_row,
    'cricket': process_cricket_row,
}


def reset_players():
    conn = sqlite3.connect(DB)
    conn.execute('DELETE FROM players')
    conn.commit()
    conn.close()


def seed_sport(sport):
    df = pd.read_csv(BASE / 'data' / f'{sport}_matches.csv').drop_duplicates()
    processor = PROCESSORS[sport]
    saved = 0
    for idx, row in df.iterrows():
        data = row.to_dict()
        result = processor(data)
        if 'error' in result:
            raise RuntimeError(f'{sport} row {idx}: {result["error"]}')
        insert_player_data(
            name=str(data.get('player_name', f'Player_{idx}')).strip(),
            team=str(data.get('team', 'Unknown')).strip() or 'Unknown',
            sport=sport,
            raw_stats_json=json.dumps(data, allow_nan=False),
            relevance=result['relevance'],
            contribution=result['contribution'],
            consistency=result['consistency'],
            combined_score=result['combined'],
            performance_level=result['category'],
        )
        saved += 1
    return saved


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reset', action='store_true', help='Clear existing player records before seeding')
    parser.add_argument('--no-seed', action='store_true', help='Train models and initialize DB without importing sample rows')
    args = parser.parse_args()

    init_db()
    if args.reset:
        reset_players()
    train_football(); train_basketball(); train_cricket()
    if not args.no_seed:
        totals = {sport: seed_sport(sport) for sport in PROCESSORS}
        print('Seeded:', totals, 'Total:', sum(totals.values()))
    print('Bootstrap complete. Start backend with: python app.py')


if __name__ == '__main__':
    main()
