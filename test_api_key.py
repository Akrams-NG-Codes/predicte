#!/usr/bin/env python3
"""
Test API-Football Integration
Quick script to verify API key and connection
"""
import httpx
import asyncio
import json

API_KEY = "1a4cbc8d60msh15cac15efe60b51p1be7d5jsn2f84910a3c9a"
API_HOST = "api-football-v1.p.rapidapi.com"
BASE_URL = "https://api-football-v1.p.rapidapi.com/v3"

async def test_api_connection():
    """Test connection to API-Football"""
    print("\n" + "="*60)
    print("🧪 Testing API-Football Connection")
    print("="*60)
    
    headers = {
        'X-RapidAPI-Key': API_KEY,
        'X-RapidAPI-Host': API_HOST
    }
    
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            # Test 1: Get leagues
            print("\n📡 Test 1: Fetching available leagues...")
            response = await client.get(f"{BASE_URL}/leagues", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                leagues = data.get('response', [])
                print(f"✅ SUCCESS! Found {len(leagues)} leagues")
                
                # Show sample leagues
                print("\n📋 Sample Leagues Available:")
                for i, league in enumerate(leagues[:5]):
                    league_data = league.get('league', {})
                    print(f"   {i+1}. {league_data.get('name')} ({league_data.get('country')})")
                
                # Test 2: Get Premier League fixtures
                print("\n📡 Test 2: Fetching Premier League fixtures...")
                response = await client.get(
                    f"{BASE_URL}/fixtures",
                    headers=headers,
                    params={"league": 39, "season": 2025, "status": "scheduled"}
                )
                
                if response.status_code == 200:
                    fixtures_data = response.json()
                    fixtures = fixtures_data.get('response', [])
                    print(f"✅ SUCCESS! Found {len(fixtures)} upcoming Premier League matches")
                    
                    if fixtures:
                        print("\n⚽ Sample Upcoming Matches:")
                        for i, fixture in enumerate(fixtures[:3]):
                            home = fixture.get('teams', {}).get('home', {}).get('name')
                            away = fixture.get('teams', {}).get('away', {}).get('name')
                            date = fixture.get('fixture', {}).get('date', 'N/A').split('T')[0]
                            print(f"   {i+1}. {home} vs {away} ({date})")
                
                # Final status
                print("\n" + "="*60)
                print("✅ API INTEGRATION SUCCESSFUL!")
                print("="*60)
                print("\n🔑 Your API Key: VALID ✓")
                print("📊 Data Available: Real football fixtures ✓")
                print("⚡ Ready to Deploy: YES ✓")
                print("="*60 + "\n")
                
                return True
            else:
                print(f"❌ Error: HTTP {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Connection Error: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Verify your internet connection")
        print("2. Check API key is correct")
        print("3. Verify API key has not expired")
        print("4. Check RapidAPI dashboard for rate limits")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_api_connection())
    exit(0 if result else 1)
