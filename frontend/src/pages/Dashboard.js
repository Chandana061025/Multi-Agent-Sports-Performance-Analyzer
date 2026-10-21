import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { toast } from 'sonner';
import { TrendingUp, Users, Target, Award } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://127.0.0.1:5001';
const API = `${BACKEND_URL}/api`;

const Dashboard = ({ user, sport, onLogout }) => {
  const [stats, setStats] = useState(null);
  const [players, setPlayers] = useState([]);
  const [filteredPlayers, setFilteredPlayers] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, [sport]);

  useEffect(() => {
    if (searchTerm) {
      const filtered = players.filter(p =>
        p.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        p.team.toLowerCase().includes(searchTerm.toLowerCase())
      );
      setFilteredPlayers(filtered);
    } else {
      setFilteredPlayers(players);
    }
  }, [searchTerm, players]);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const [statsRes, playersRes] = await Promise.all([
        axios.get(`${API}/dashboard_stats`, { 
          params: { sport: sport.toLowerCase() } 
        }),
        axios.get(`${API}/view_database`, { 
          params: { sport: sport.toLowerCase(), limit: 100 } 
        })

      ]);

      setStats(statsRes.data.stats);
      setPlayers(playersRes.data.players);
      setFilteredPlayers(playersRes.data.players);
    } catch (error) {
      toast.error('Failed to load dashboard data');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const getChartData = () => {
    if (!stats) return [];
    return [
      { name: 'Relevance', value: stats.avg_relevance },
      { name: 'Contribution', value: stats.avg_contribution },
      { name: 'Consistency', value: stats.avg_consistency }
    ];
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-white text-xl">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen" style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
      <nav className="bg-white shadow-lg" data-testid="dashboard-navbar">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif', color: '#667eea' }}>
            Sports Performance Analyzer
          </h1>
          <div className="flex items-center gap-4">
            <span className="px-4 py-2 bg-purple-100 rounded-full text-sm font-semibold text-purple-700 capitalize">
              {sport}
            </span>
            <span className="text-gray-700">{user.username}</span>
            <Button onClick={onLogout} variant="destructive" data-testid="logout-btn">
              Logout
            </Button>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <Card className="bg-gradient-to-br from-purple-500 to-purple-700 text-white" data-testid="kpi-relevance">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium opacity-90">Avg Relevance</CardTitle>
              <Target className="h-5 w-5" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>
                {stats?.avg_relevance?.toFixed(1) || 0}
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-blue-500 to-blue-700 text-white" data-testid="kpi-contribution">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium opacity-90">Avg Contribution</CardTitle>
              <Award className="h-5 w-5" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>
                {stats?.avg_contribution?.toFixed(1) || 0}
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-green-500 to-green-700 text-white" data-testid="kpi-consistency">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium opacity-90">Avg Consistency</CardTitle>
              <TrendingUp className="h-5 w-5" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>
                {stats?.avg_consistency?.toFixed(1) || 0}
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-orange-500 to-orange-700 text-white" data-testid="kpi-players">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium opacity-90">Total Players</CardTitle>
              <Users className="h-5 w-5" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif' }}>
                {stats?.total_players || 0}
              </div>
            </CardContent>
          </Card>
        </div>

        <Card className="mb-8" data-testid="chart-card">
          <CardHeader>
            <CardTitle>KPI Overview</CardTitle>
          </CardHeader>
          <CardContent>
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

        <Card className="mb-8">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>Quick Actions</CardTitle>
            <div className="flex gap-4">
              <Link to="/single-player">
                <Button data-testid="add-single-player-btn" style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
                  Add Single Player
                </Button>
              </Link>
              {user.role === 'owner' && (
                <Link to="/upload">
                  <Button variant="secondary" data-testid="bulk-upload-btn">
                    Bulk Upload
                  </Button>
                </Link>
              )}
            </div>
          </CardHeader>
        </Card>

        <Card data-testid="players-table">
          <CardHeader>
            <div className="flex justify-between items-center">
              <CardTitle>Player Records</CardTitle>
              <Input
                placeholder="Search by name or team..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="max-w-sm"
                data-testid="search-input"
              />
            </div>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b bg-black-50">
                    <th className="px-4 py-3 text-left text-sm font-semibold">Name</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold">Team</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold">Sport</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold">Relevance</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold">Contribution</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold">Consistency</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold">Combined</th>
                    <th className="px-4 py-3 text-left text-sm font-semibold">Level</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredPlayers.map((player, idx) => (
                    <tr key={player.id || idx} className="border-b hover:bg-gray-50" data-testid={`player-row-${idx}`}>
                      <td className="px-4 py-3">{player.name}</td>
                      <td className="px-4 py-3">{player.team}</td>
                      <td className="px-4 py-3 capitalize">{player.sport}</td>
                      <td className="px-4 py-3">{player.relevance?.toFixed(1)}</td>
                      <td className="px-4 py-3">{player.contribution?.toFixed(1)}</td>
                      <td className="px-4 py-3">{player.consistency?.toFixed(1)}</td>
                      <td className="px-4 py-3 font-semibold">{player.combined_score?.toFixed(1)}</td>
                      <td className="px-4 py-3">
                        <span
                          className={`px-3 py-1 rounded-full text-xs font-semibold ${player.performance_level === 'Good'
                            ? 'bg-green-100 text-green-800'
                            : player.performance_level === 'Average'
                              ? 'bg-yellow-100 text-yellow-800'
                              : 'bg-red-100 text-red-800'
                            }`}
                          data-testid={`performance-level-${idx}`}
                        >
                          {player.performance_level}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {filteredPlayers.length === 0 && (
                <div className="text-center py-8 text-gray-500">
                  No players found
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;
