import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Label } from '../components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { toast } from 'sonner';
import { ArrowLeft, Upload } from 'lucide-react';
import Papa from 'papaparse';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://127.0.0.1:5001';
const API = `${BACKEND_URL}/api`;

const BulkUpload = ({ user, sport, onLogout }) => {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState([]);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile && selectedFile.name.endsWith('.csv')) {
      setFile(selectedFile);
      
      // Preview CSV
      Papa.parse(selectedFile, {
        header: true,
        preview: 5,
        complete: (results) => {
          setPreview(results.data);
        }
      });
    } else {
      toast.error('Please select a CSV file');
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    
    if (!file) {
      toast.error('Please select a file');
      return;
    }

    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('sport', sport);

    try {
      const response = await axios.post(`${API}/upload_file`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      if (response.data.success) {
        setResult(response.data);
        toast.success(`Successfully analyzed ${response.data.saved} players!`);
        setFile(null);
        setPreview([]);
      }
    } catch (error) {
      toast.error(error.response?.data?.error || 'Upload failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen" style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
      <nav className="bg-white shadow-lg" data-testid="bulk-upload-navbar">
        <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center gap-4">
            <Link to="/dashboard">
              <Button variant="ghost" data-testid="back-to-dashboard-btn">
                <ArrowLeft className="mr-2 h-4 w-4" />
                Back to Dashboard
              </Button>
            </Link>
            <h1 className="text-2xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif', color: '#667eea' }}>
              Bulk Upload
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

      <div className="max-w-5xl mx-auto px-4 py-8">
        <Card data-testid="upload-form-card">
          <CardHeader>
            <CardTitle>Upload CSV File</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleUpload} className="space-y-6">
              <div className="space-y-2">
                <Label htmlFor="csv-file">Select CSV File</Label>
                <div className="flex items-center gap-4">
                  <input
                    id="csv-file"
                    data-testid="file-input"
                    type="file"
                    accept=".csv"
                    onChange={handleFileChange}
                    className="block w-full text-sm text-gray-500
                      file:mr-4 file:py-2 file:px-4
                      file:rounded-full file:border-0
                      file:text-sm file:font-semibold
                      file:bg-purple-50 file:text-purple-700
                      hover:file:bg-purple-100
                      file:cursor-pointer"
                  />
                </div>
              </div>

              {preview.length > 0 && (
                <div className="space-y-2" data-testid="preview-section">
                  <Label>Preview (First 5 rows)</Label>
                  <div className="overflow-x-auto border rounded-lg">
                    <table className="w-full text-sm">
                      <thead className="bg-gray-50">
                        <tr>
                          {Object.keys(preview[0]).map((key, idx) => (
                            <th key={idx} className="px-4 py-2 text-left font-semibold">
                              {key}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {preview.map((row, idx) => (
                          <tr key={idx} className="border-t">
                            {Object.values(row).map((val, vidx) => (
                              <td key={vidx} className="px-4 py-2">
                                {val}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              <Button 
                type="submit" 
                className="w-full" 
                disabled={loading || !file}
                data-testid="upload-submit-btn"
                style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
              >
                <Upload className="mr-2 h-4 w-4" />
                {loading ? 'Uploading...' : 'Upload and Analyze'}
              </Button>
            </form>
          </CardContent>
        </Card>

        {result && (
          <Card className="mt-8" data-testid="upload-results">
            <CardHeader>
              <CardTitle>Upload Results</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                <div className="bg-blue-100 p-4 rounded-lg">
                  <div className="text-sm text-gray-600">Total Rows</div>
                  <div className="text-3xl font-bold text-blue-700">{result.total}</div>
                </div>
                <div className="bg-green-100 p-4 rounded-lg">
                  <div className="text-sm text-gray-600">Successfully Saved</div>
                  <div className="text-3xl font-bold text-green-700">{result.saved}</div>
                </div>
                <div className="bg-red-100 p-4 rounded-lg">
                  <div className="text-sm text-gray-600">Errors</div>
                  <div className="text-3xl font-bold text-red-700">{result.errors.length}</div>
                </div>
              </div>

              {result.errors.length > 0 && (
                <div className="mt-4">
                  <Label className="text-red-600">Errors (showing first 10):</Label>
                  <ul className="list-disc list-inside mt-2 space-y-1 text-sm text-red-600">
                    {result.errors.map((err, idx) => (
                      <li key={idx}>{err}</li>
                    ))}
                  </ul>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        <Card className="mt-8">
          <CardHeader>
            <CardTitle>CSV Format Guide</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-sm space-y-2">
              <p className="font-semibold">Required columns for {sport}:</p>
              {sport === 'football' && (
                <p className="text-gray-600">
                  player_name, team, minutes, goals, assists, shots, shots_on_target, pass_accuracy, key_passes, tackles, interceptions, dribbles, xg
                </p>
              )}
              {sport === 'basketball' && (
                <p className="text-gray-600">
                  player_name, team, minutes, points, assists, rebounds, steals, blocks, turnovers, three_pointers, field_goals_attempted, free_throws_attempted
                </p>
              )}
              {sport === 'cricket' && (
                <p className="text-gray-600">
                  player_name, team, runs, balls, fours, sixes, strike_rate, wickets, overs, runs_conceded, economy, maidens, catches
                </p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default BulkUpload;
