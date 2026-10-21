import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { toast } from 'sonner';
import { ArrowLeft } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://127.0.0.1:5001';
const API = `${BACKEND_URL}/api`;

const SinglePlayer = ({ user, sport, onLogout }) => {
  const [playerData, setPlayerData] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const getFieldsForSport = () => {
    switch (sport) {
      case 'football':
        return [
          { name: 'player_name', label: 'Player Name', type: 'text' },
          { name: 'team', label: 'Team', type: 'text' },
          { name: 'minutes', label: 'Minutes Played', type: 'number' },
          { name: 'goals', label: 'Goals', type: 'number' },
          { name: 'assists', label: 'Assists', type: 'number' },
          { name: 'shots', label: 'Shots', type: 'number' },
          { name: 'shots_on_target', label: 'Shots on Target', type: 'number' },
          { name: 'pass_accuracy', label: 'Pass Accuracy (%)', type: 'number' },
          { name: 'key_passes', label: 'Key Passes', type: 'number' },
          { name: 'tackles', label: 'Tackles', type: 'number' },
          { name: 'interceptions', label: 'Interceptions', type: 'number' },
          { name: 'dribbles', label: 'Dribbles', type: 'number' },
          { name: 'xg', label: 'Expected Goals (xG)', type: 'number', step: '0.1' },
          { name: 'vo2_max', label: 'VO₂ Max', type: 'number', step: '0.1' },
          { name: 'sprint_30m_sec', label: '30m Sprint Time (sec)', type: 'number', step: '0.1' },
          { name: 'strength_index', label: 'Strength Index (0-100)', type: 'number', step: '1' }
        ];
      case 'basketball':
        return [
          { name: 'player_name', label: 'Player Name', type: 'text' },
          { name: 'team', label: 'Team', type: 'text' },
          { name: 'minutes', label: 'Minutes Played', type: 'number' },
          { name: 'points', label: 'Points', type: 'number' },
          { name: 'assists', label: 'Assists', type: 'number' },
          { name: 'rebounds', label: 'Rebounds', type: 'number' },
          { name: 'steals', label: 'Steals', type: 'number' },
          { name: 'blocks', label: 'Blocks', type: 'number' },
          { name: 'turnovers', label: 'Turnovers', type: 'number' },
          { name: 'three_pointers', label: '3-Pointers Made', type: 'number' },
          { name: 'field_goals_attempted', label: 'Field Goals Attempted', type: 'number' },
          { name: 'free_throws_attempted', label: 'Free Throws Attempted', type: 'number' },
          { name: 'vo2_max', label: 'VO₂ Max', type: 'number', step: '0.1' },
          { name: 'sprint_30m_sec', label: '30m Sprint Time (sec)', type: 'number', step: '0.1' },
          { name: 'strength_index', label: 'Strength Index (0-100)', type: 'number', step: '1' }
        ];
      case 'cricket':
        return [
          { name: 'player_name', label: 'Player Name', type: 'text' },
          { name: 'team', label: 'Team', type: 'text' },
          { name: 'runs', label: 'Runs', type: 'number' },
          { name: 'balls', label: 'Balls Faced', type: 'number' },
          { name: 'fours', label: 'Fours', type: 'number' },
          { name: 'sixes', label: 'Sixes', type: 'number' },
          { name: 'strike_rate', label: 'Strike Rate', type: 'number', step: '0.1' },
          { name: 'wickets', label: 'Wickets', type: 'number' },
          { name: 'overs', label: 'Overs Bowled', type: 'number', step: '0.1' },
          { name: 'runs_conceded', label: 'Runs Conceded', type: 'number' },
          { name: 'economy', label: 'Economy Rate', type: 'number', step: '0.1' },
          { name: 'maidens', label: 'Maiden Overs', type: 'number' },
          { name: 'catches', label: 'Catches', type: 'number' },
          { name: 'vo2_max', label: 'VO₂ Max', type: 'number', step: '0.1' },
          { name: 'sprint_30m_sec', label: '30m Sprint Time (sec)', type: 'number', step: '0.1' },
          { name: 'strength_index', label: 'Strength Index (0-100)', type: 'number', step: '1' }
        ];
      default:
        return [];
    }
  };

  const handleChange = (field, value) => {
    setPlayerData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await axios.post(`${API}/analyze_player`, {
        sport,
        player_data: playerData
      });

      if (response.data.success) {
        setResult(response.data);
        toast.success('Player analyzed and saved successfully!');
      }
    } catch (error) {
      toast.error(error.response?.data?.error || 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const getChartData = () => {
    if (!result) return [];
    return [
      { name: 'Relevance', value: result.kpis.relevance },
      { name: 'Contribution', value: result.kpis.contribution },
      { name: 'Consistency', value: result.kpis.consistency }
    ];
  };

  return (
    <div className="min-h-screen" style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
      <nav className="bg-white shadow-lg" data-testid="single-player-navbar">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center gap-4">
            <Link to="/dashboard">
              <Button variant="ghost" data-testid="back-to-dashboard-btn">
                <ArrowLeft className="mr-2 h-4 w-4" />
                Back to Dashboard
              </Button>
            </Link>
            <h1 className="text-2xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif', color: '#667eea' }}>
              Add Single Player
            </h1>
          </div>
          <div className="flex items-center gap-4">
            <span className="px-4 py-2 bg-purple-100 rounded-full text-sm font-semibold text-purple-700 capitalize">
              {sport}
            </span>
            <Button onClick={onLogout} variant="destructive" data-testid="logout-btn">
              Logout
            </Button>
          </div>
        </div>
      </nav>

      <div className="max-w-4xl mx-auto px-4 py-8">
        <Card data-testid="player-form-card">
          <CardHeader>
            <CardTitle>Enter Player Stats</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {getFieldsForSport().map(field => (
                  <div key={field.name} className="space-y-2">
                    <Label htmlFor={field.name}>{field.label}</Label>
                    <Input
                      id={field.name}
                      data-testid={`input-${field.name}`}
                      type={field.type}
                      step={field.step}
                      placeholder={field.label}
                      value={playerData[field.name] || ''}
                      onChange={(e) => handleChange(field.name, e.target.value)}
                      required
                    />
                  </div>
                ))}
              </div>

              <Button 
                type="submit" 
                className="w-full" 
                disabled={loading}
                data-testid="analyze-submit-btn"
                style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
              >
                {loading ? 'Analyzing...' : 'Analyze Player'}
              </Button>
            </form>
          </CardContent>
        </Card>

        {result && (
          <div className="mt-8 space-y-6" data-testid="results-section">
            <Card>
              <CardHeader>
                <CardTitle>Analysis Results</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-purple-100 p-4 rounded-lg" data-testid="result-relevance">
                    <div className="text-sm text-gray-600">Relevance</div>
                    <div className="text-2xl font-bold text-purple-700">{result.kpis.relevance}</div>
                  </div>
                  <div className="bg-blue-100 p-4 rounded-lg" data-testid="result-contribution">
                    <div className="text-sm text-gray-600">Contribution</div>
                    <div className="text-2xl font-bold text-blue-700">{result.kpis.contribution}</div>
                  </div>
                  <div className="bg-green-100 p-4 rounded-lg" data-testid="result-consistency">
                    <div className="text-sm text-gray-600">Consistency</div>
                    <div className="text-2xl font-bold text-green-700">{result.kpis.consistency}</div>
                  </div>
                  <div className="bg-orange-100 p-4 rounded-lg" data-testid="result-combined">
                    <div className="text-sm text-gray-600">Combined Score</div>
                    <div className="text-2xl font-bold text-orange-700">{result.kpis.combined}</div>
                  </div>
                  <div className="bg-yellow-100 p-4 rounded-lg" data-testid="result-fitness">
                    <div className="text-sm text-gray-600">Fitness Score</div>
                    <div className="text-2xl font-bold text-yellow-700">{result.kpis.fitness_score}</div>
                  </div>
                </div>

                <div className="mb-4">
                  <span className="text-sm text-gray-600">Performance Level: </span>
                  <span
                    className={`px-4 py-2 rounded-full text-sm font-semibold ${
                      result.kpis.category === 'Good'
                        ? 'bg-green-100 text-green-800'
                        : result.kpis.category === 'Average'
                        ? 'bg-yellow-100 text-yellow-800'
                        : 'bg-red-100 text-red-800'
                    }`}
                    data-testid="result-category"
                  >
                    {result.kpis.category}
                  </span>
                </div>

                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={getChartData()}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis domain={[0, 100]} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="value" fill="#667eea" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </div>
  );
};

export default SinglePlayer;
