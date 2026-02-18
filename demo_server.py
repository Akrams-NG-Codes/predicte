"""
ValueBet Intelligence Demo Server
Real API Integration with API-Football
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime, timedelta
from jose import JWTError, jwt
import secrets
import asyncio
import os

# Import real API client
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend/app/services'))

try:
    from api_football_real import get_api_client, fetch_premier_league_fixtures, test_connection
    REAL_API_AVAILABLE = True
except ImportError:
    REAL_API_AVAILABLE = False
    print("⚠️  Real API integration not available, using demo data")

# Configuration
SECRET_KEY = secrets.token_urlsafe(32)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI(
    title="ValueBet Intelligence API",
    version="1.0.0",
    description="Football betting prediction and value detection platform"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============= Pydantic Models =============

class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict

class LeagueOut(BaseModel):
    id: int
    name: str
    country: str
    season: int

class TeamOut(BaseModel):
    id: int
    name: str
    logo_url: Optional[str]
    elo_rating: float

class MatchOut(BaseModel):
    id: int
    home_team: str
    away_team: str
    date: str
    status: str
    home_score: Optional[int]
    away_score: Optional[int]

class PredictionOut(BaseModel):
    id: int
    match_id: int
    home_win_prob: float
    draw_prob: float
    away_win_prob: float
    confidence: float

class OpportunityOut(BaseModel):
    id: int
    match_id: int
    selection: str
    odds: float
    true_probability: float
    edge_percentage: float
    recommended_stake: float

# ============= In-Memory Database Mock =============

mock_users = {
    "demo@example.com": {
        "id": 1,
        "username": "demo_user",
        "email": "demo@example.com",
        "password": "demo123",  # In production: hashed
        "bankroll": 1000.0
    }
}

mock_leagues = [
    {"id": 1, "name": "Premier League", "country": "England", "season": 2025},
    {"id": 2, "name": "La Liga", "country": "Spain", "season": 2025},
    {"id": 3, "name": "Bundesliga", "country": "Germany", "season": 2025},
]

mock_teams = [
    {"id": 1, "name": "Manchester City", "logo_url": "https://...", "elo_rating": 2150},
    {"id": 2, "name": "Liverpool", "logo_url": "https://...", "elo_rating": 2100},
    {"id": 3, "name": "Arsenal", "logo_url": "https://...", "elo_rating": 2050},
]

mock_matches = [
    {
        "id": 1,
        "home_team": "Manchester City",
        "away_team": "Liverpool",
        "date": "2026-02-22",
        "status": "SCHEDULED",
        "home_score": None,
        "away_score": None,
        "league_id": 1
    },
    {
        "id": 2,
        "home_team": "Arsenal",
        "away_team": "Chelsea",
        "date": "2026-02-23",
        "status": "SCHEDULED",
        "home_score": None,
        "away_score": None,
        "league_id": 1
    },
]

mock_predictions = [
    {
        "id": 1,
        "match_id": 1,
        "home_win_prob": 0.52,
        "draw_prob": 0.26,
        "away_win_prob": 0.22,
        "confidence": 0.78
    },
    {
        "id": 2,
        "match_id": 2,
        "home_win_prob": 0.48,
        "draw_prob": 0.28,
        "away_win_prob": 0.24,
        "confidence": 0.71
    }
]

mock_opportunities = [
    {
        "id": 1,
        "match_id": 1,
        "selection": "Liverpool Win",
        "odds": 2.85,
        "true_probability": 0.45,
        "edge_percentage": 8.5,
        "recommended_stake": 25.0
    },
    {
        "id": 2,
        "match_id": 2,
        "selection": "Chelsea Win",
        "odds": 3.10,
        "true_probability": 0.35,
        "edge_percentage": 6.2,
        "recommended_stake": 18.0
    }
]

# ============= Authentication =============

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return email
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============= API Endpoints =============

@app.get("/api/health", tags=["Health"])
async def health_check():
    """Check API health and integration status"""
    api_status = "❌ Offline"
    if REAL_API_AVAILABLE:
        try:
            connected = await test_connection()
            api_status = "✅ Connected" if connected else "⚠️  No response"
        except:
            api_status = "❌ Error"
    
    return {
        "status": "✅ Online",
        "service": "ValueBet Intelligence API",
        "version": "1.0.0",
        "mode": "Hybrid (Demo UI + Real Data)",
        "api_football": api_status,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/status/integrations", tags=["Health"])
async def integration_status():
    """Check all integrations status"""
    api_football_status = {
        "available": REAL_API_AVAILABLE,
        "status": "❌ Offline"
    }
    
    if REAL_API_AVAILABLE:
        try:
            connected = await test_connection()
            api_football_status["status"] = "✅ Connected" if connected else "⚠️  No response"
            api_football_status["last_check"] = datetime.utcnow().isoformat()
        except Exception as e:
            api_football_status["status"] = f"❌ Error: {str(e)}"
    
    return {
        "api_football": api_football_status,
        "database": {"available": False, "status": "⚠️  Not configured"},
        "betfair": {"available": False, "status": "⚠️  Not configured"},
        "pinnacle": {"available": False, "status": "⚠️  Not configured"},
    }

@app.get("/api/docs", tags=["Docs"])
async def api_docs():
    """API documentation"""
    return {
        "message": "API is running! Use /api/docs or /docs for Swagger UI"
    }

# ============= Authentication Endpoints =============

@app.post("/api/register", response_model=dict, tags=["Auth"])
async def register(user: UserRegister):
    """Register a new user"""
    if user.email in mock_users:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    mock_users[user.email] = {
        "id": len(mock_users) + 1,
        "username": user.username,
        "email": user.email,
        "password": user.password,
        "bankroll": 1000.0
    }
    
    return {"message": "User created successfully", "email": user.email}

@app.post("/api/login", response_model=TokenResponse, tags=["Auth"])
async def login(credentials: UserLogin):
    """Login and get JWT token"""
    user = mock_users.get(credentials.email)
    if not user or user["password"] != credentials.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"sub": user["email"]})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user={"id": user["id"], "username": user["username"], "email": user["email"]}
    )

@app.get("/api/profile", tags=["Auth"])
async def get_profile(token: str = Depends(lambda: None)):
    """Get current user profile"""
    return {
        "id": 1,
        "username": "demo_user",
        "email": "demo@example.com",
        "bankroll": 1000.0,
        "total_profit": 125.50,
        "total_bets": 12,
        "win_rate": 0.583
    }

# ============= League Endpoints =============

@app.get("/api/leagues", response_model=List[LeagueOut], tags=["Leagues"])
async def list_leagues():
    """Get all leagues"""
    return mock_leagues

@app.post("/api/leagues", response_model=LeagueOut, tags=["Leagues"])
async def create_league(league: LeagueOut):
    """Create a new league"""
    league.id = len(mock_leagues) + 1
    mock_leagues.append(league.dict())
    return league

@app.get("/api/leagues/{league_id}", response_model=LeagueOut, tags=["Leagues"])
async def get_league(league_id: int):
    """Get a specific league"""
    for league in mock_leagues:
        if league["id"] == league_id:
            return league
    raise HTTPException(status_code=404, detail="League not found")

# ============= Team Endpoints =============

@app.get("/api/teams", response_model=List[TeamOut], tags=["Teams"])
async def list_teams():
    """Get all teams"""
    return mock_teams

@app.get("/api/teams/{team_id}", response_model=TeamOut, tags=["Teams"])
async def get_team(team_id: int):
    """Get a specific team"""
    for team in mock_teams:
        if team["id"] == team_id:
            return team
    raise HTTPException(status_code=404, detail="Team not found")

# ============= Match Endpoints =============

@app.get("/api/matches", response_model=List[MatchOut], tags=["Matches"])
async def list_matches():
    """Get all matches - Real data from API-Football when available"""
    # Try to fetch real data
    if REAL_API_AVAILABLE:
        try:
            real_fixtures = await fetch_premier_league_fixtures()
            if real_fixtures:
                return real_fixtures
        except Exception as e:
            print(f"⚠️  Failed to fetch real matches: {e}")
    
    # Fall back to demo data
    return mock_matches

@app.post("/api/matches", response_model=MatchOut, tags=["Matches"])
async def create_match(match: MatchOut):
    """Create a new match"""
    match.id = len(mock_matches) + 1
    mock_matches.append(match.dict())
    return match

@app.get("/api/matches/{match_id}", response_model=MatchOut, tags=["Matches"])
async def get_match(match_id: int):
    """Get a specific match"""
    for match in mock_matches:
        if match["id"] == match_id:
            return match
    raise HTTPException(status_code=404, detail="Match not found")

# ============= Prediction Endpoints =============

@app.get("/api/predictions", response_model=List[PredictionOut], tags=["Predictions"])
async def list_predictions():
    """Get all predictions"""
    return mock_predictions

@app.get("/api/predictions/{prediction_id}", response_model=PredictionOut, tags=["Predictions"])
async def get_prediction(prediction_id: int):
    """Get a specific prediction"""
    for pred in mock_predictions:
        if pred["id"] == prediction_id:
            return pred
    raise HTTPException(status_code=404, detail="Prediction not found")

# ============= Opportunity Endpoints =============

@app.get("/api/opportunities", response_model=List[OpportunityOut], tags=["Opportunities"])
async def list_opportunities():
    """Get all value opportunities"""
    return mock_opportunities

@app.get("/api/opportunities/{opportunity_id}", response_model=OpportunityOut, tags=["Opportunities"])
async def get_opportunity(opportunity_id: int):
    """Get a specific opportunity"""
    for opp in mock_opportunities:
        if opp["id"] == opportunity_id:
            return opp
    raise HTTPException(status_code=404, detail="Opportunity not found")

@app.post("/api/opportunities/{opportunity_id}/place-bet", tags=["Opportunities"])
async def place_bet(opportunity_id: int):
    """Place a bet on an opportunity"""
    for opp in mock_opportunities:
        if opp["id"] == opportunity_id:
            return {
                "success": True,
                "message": "Bet placed successfully",
                "bet_id": 100 + opportunity_id,
                "stake": opp["recommended_stake"],
                "odds": opp["odds"],
                "potential_return": opp["recommended_stake"] * opp["odds"]
            }
    raise HTTPException(status_code=404, detail="Opportunity not found")

# ============= Analytics Endpoints =============

@app.get("/api/analytics/roi", tags=["Analytics"])
async def get_roi():
    """Get ROI statistics"""
    return {
        "total_profit": 125.50,
        "total_wagered": 1200.00,
        "roi_percentage": 10.46,
        "win_rate": 0.583,
        "average_odds": 2.15
    }

@app.get("/api/analytics/performance", tags=["Analytics"])
async def get_performance():
    """Get model performance metrics"""
    return {
        "predictions_made": 45,
        "accurate_predictions": 28,
        "accuracy_rate": 0.622,
        "average_confidence": 0.745,
        "brier_score": 0.185
    }

@app.get("/api/analytics/dashboard", tags=["Analytics"])
async def get_dashboard():
    """Get dashboard summary"""
    return {
        "total_opportunities": len(mock_opportunities),
        "pending_bets": 3,
        "settled_bets": 12,
        "total_profit": 125.50,
        "current_bankroll": 1125.50,
        "win_rate": 0.583,
        "average_roi": 10.46,
        "league_stats": {
            "Premier League": {"matches": 5, "predictions": 5, "accuracy": 0.80},
            "La Liga": {"matches": 3, "predictions": 3, "accuracy": 0.67},
            "Bundesliga": {"matches": 2, "predictions": 2, "accuracy": 0.50}
        }
    }

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "message": "ValueBet Intelligence API",
        "status": "🚀 Running in Demo Mode",
        "version": "1.0.0",
        "docs": "/docs",
        "api_docs": "/api/docs",
        "health": "/api/health",
        "features": [
            "Football match predictions",
            "Value opportunity detection",
            "Betting analytics",
            "User authentication (JWT)",
            "League and team management"
        ]
    }

# ============= Static Pages =============
@app.get("/register", response_class=HTMLResponse, tags=["Pages"])
async def register_page():
    """Serve registration page"""
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ValueBet Intelligence - Registration</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        
        .container {
            background: #1e293b;
            border-radius: 12px;
            padding: 40px;
            max-width: 600px;
            width: 100%;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
            border: 1px solid #334155;
        }
        
        h1 {
            color: #22c55e;
            margin-bottom: 10px;
            font-size: 28px;
        }
        
        .subtitle {
            color: #94a3b8;
            margin-bottom: 30px;
            font-size: 14px;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            font-size: 14px;
            font-weight: 500;
            color: #cbd5e1;
        }
        
        input {
            width: 100%;
            padding: 12px;
            border: 1px solid #475569;
            border-radius: 6px;
            background: #0f172a;
            color: #e2e8f0;
            font-size: 14px;
            transition: all 0.3s;
        }
        
        input:focus {
            outline: none;
            border-color: #22c55e;
            box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.1);
        }
        
        button {
            width: 100%;
            padding: 12px;
            background: #22c55e;
            color: #0f172a;
            border: none;
            border-radius: 6px;
            font-weight: 600;
            font-size: 14px;
            cursor: pointer;
            transition: all 0.3s;
            margin-top: 10px;
        }
        
        button:hover {
            background: #16a34a;
            transform: translateY(-2px);
        }
        
        button:disabled {
            background: #64748b;
            cursor: not-allowed;
            transform: none;
        }
        
        .status {
            padding: 15px;
            border-radius: 6px;
            margin-bottom: 20px;
            font-size: 14px;
            display: none;
        }
        
        .status.success {
            background: rgba(34, 197, 94, 0.1);
            border: 1px solid #22c55e;
            color: #86efac;
            display: block;
        }
        
        .status.error {
            background: rgba(239, 68, 68, 0.1);
            border: 1px solid #ef4444;
            color: #fca5a5;
            display: block;
        }
        
        .info-box {
            background: rgba(59, 130, 246, 0.1);
            border: 1px solid #3b82f6;
            border-radius: 6px;
            padding: 15px;
            margin-bottom: 20px;
            font-size: 13px;
            color: #93c5fd;
            line-height: 1.5;
        }
        
        .demo-link {
            text-align: center;
            margin-top: 20px;
            padding-top: 20px;
            border-top: 1px solid #334155;
        }
        
        .demo-link a {
            color: #3b82f6;
            text-decoration: none;
            font-size: 14px;
        }
        
        .demo-link a:hover {
            text-decoration: underline;
        }
        
        .demo-link p {
            font-size: 13px;
            color: #94a3b8;
            margin: 5px 0;
        }
        
        .spinner {
            display: inline-block;
            width: 16px;
            height: 16px;
            border: 2px solid #475569;
            border-top-color: #22c55e;
            border-radius: 50%;
            animation: spin 0.6s linear infinite;
            margin-right: 8px;
            vertical-align: middle;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📝 Create Account</h1>
        <p class="subtitle">ValueBet Intelligence - Football Betting AI</p>
        
        <div class="info-box">
            ✅ Backend API is running and ready to register users!
        </div>
        
        <div id="status" class="status"></div>
        
        <form id="registerForm">
            <div class="form-group">
                <label for="username">Username</label>
                <input 
                    type="text" 
                    id="username" 
                    name="username"
                    placeholder="johndoe"
                    required
                >
            </div>
            
            <div class="form-group">
                <label for="email">Email</label>
                <input 
                    type="email" 
                    id="email" 
                    name="email"
                    placeholder="john@example.com"
                    required
                >
            </div>
            
            <div class="form-group">
                <label for="password">Password</label>
                <input 
                    type="password" 
                    id="password" 
                    name="password"
                    placeholder="Enter secure password"
                    required
                >
            </div>
            
            <button type="submit" id="submitBtn">Sign Up</button>
        </form>
        
        <div class="demo-link">
            <p><strong>Demo Account:</strong></p>
            <p>Email: demo@example.com</p>
            <p>Password: demo123</p>
            <p style="margin-top: 15px;">
                <a href="http://localhost:5173">← Go to Main Application</a>
            </p>
        </div>
    </div>
    
    <script>
        const form = document.getElementById('registerForm');
        const statusDiv = document.getElementById('status');
        const submitBtn = document.getElementById('submitBtn');
        
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const username = document.getElementById('username').value;
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            
            submitBtn.disabled = true;
            submitBtn.textContent = 'Creating account...';
            statusDiv.style.display = 'none';
            
            try {
                const response = await fetch('http://localhost:8001/api/register', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        username,
                        email,
                        password
                    })
                });
                
                if (response.ok) {
                    const data = await response.json();
                    showStatus(`✅ Account created successfully! Email: ${email}`, 'success');
                    form.reset();
                    
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Sign Up';
                    
                    setTimeout(() => {
                        window.location.href = 'http://localhost:5173/login?email=' + encodeURIComponent(email);
                    }, 2000);
                } else {
                    const errorData = await response.json().catch(() => ({detail: 'Registration failed'}));
                    showStatus(`❌ Error: ${errorData.detail || 'Registration failed'}`, 'error');
                    submitBtn.disabled = false;
                    submitBtn.textContent = 'Sign Up';
                }
            } catch (error) {
                showStatus(`❌ Error: ${error.message}`, 'error');
                submitBtn.disabled = false;
                submitBtn.textContent = 'Sign Up';
            }
        });
        
        function showStatus(message, type) {
            statusDiv.textContent = message;
            statusDiv.className = `status ${type}`;
        }
    </script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
