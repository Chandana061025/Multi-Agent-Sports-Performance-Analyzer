import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { RadioGroup, RadioGroupItem } from '../components/ui/radio-group';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://127.0.0.1:5001';
const API = `${BACKEND_URL}/api`;
console.log("BACKEND_URL =", BACKEND_URL);
console.log("API =", API);


const Login = ({ onLogin }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('normal');
  const [sport, setSport] = useState('football');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await axios.post(`${API}/login`, {
        username,
        password,
        role
      });

      if (response.data.success) {
        const userData = response.data.user;

  // 🔑 SAVE LOGIN STATE
        localStorage.setItem("user", JSON.stringify(userData));
        localStorage.setItem("sport", sport);

        toast.success("Login successful!");
        onLogin(userData, sport);
        navigate("/dashboard");
      }

    } catch (error) {
      toast.error(error.response?.data?.error || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4" style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
      <Card className="w-full max-w-md" data-testid="login-card">
        <CardHeader className="text-center">
          <CardTitle className="text-3xl font-bold" style={{ fontFamily: 'Space Grotesk, sans-serif', color: '#667eea' }}>
            Sports Performance Analyzer
          </CardTitle>
          <CardDescription>Sign in to analyze player performance</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="username">Username</Label>
              <Input
                id="username"
                data-testid="username-input"
                type="text"
                placeholder="Enter username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                data-testid="password-input"
                type="password"
                placeholder="Enter password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            <div className="space-y-2">
              <Label>Role</Label>
              <RadioGroup value={role} onValueChange={setRole} data-testid="role-selector">
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="normal" id="normal" data-testid="role-normal" />
                  <Label htmlFor="normal" className="font-normal cursor-pointer">Normal User</Label>
                </div>
                <div className="flex items-center space-x-2">
                  <RadioGroupItem value="owner" id="owner" data-testid="role-owner" />
                  <Label htmlFor="owner" className="font-normal cursor-pointer">Club Owner/Coach</Label>
                </div>
              </RadioGroup>
            </div>

            <div className="space-y-2">
              <Label htmlFor="sport">Sport</Label>
              <Select value={sport} onValueChange={setSport}>
                <SelectTrigger id="sport" data-testid="sport-selector">
                  <SelectValue placeholder="Select sport" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="football" data-testid="sport-football">Football</SelectItem>
                  <SelectItem value="basketball" data-testid="sport-basketball">Basketball</SelectItem>
                  <SelectItem value="cricket" data-testid="sport-cricket">Cricket</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <Button 
              type="submit" 
              className="w-full" 
              disabled={loading}
              data-testid="login-submit-btn"
              style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
            >
              {loading ? 'Logging in...' : 'Login'}
            </Button>

            <div className="text-sm text-center text-gray-600 mt-4">
              <p>Demo credentials:</p>
              <p>Normal User: <strong>normaluser / password123</strong></p>
              <p>Coach: <strong>coach / password123</strong></p>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
};

export default Login;
