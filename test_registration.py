#!/usr/bin/env python3
"""
Test User Registration
"""
import httpx
import asyncio
import json

async def test_registration():
    """Test user registration"""
    
    print("\n" + "="*60)
    print("🧪 Testing User Registration")
    print("="*60)
    
    # Test data
    test_user = {
        "username": "testuser123",
        "email": "test@example.com",
        "password": "SecurePassword123!"
    }
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Step 1: Register user
            print("\n📝 Step 1: Registering new user...")
            print(f"   Email: {test_user['email']}")
            print(f"   Username: {test_user['username']}")
            
            response = await client.post(
                "http://localhost:8001/api/register",
                json=test_user
            )
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code in [200, 201]:
                print(f"   ✅ Registration successful!")
                print(f"   Response: {response.text}")
                
                # Step 2: Try to login
                print("\n🔐 Step 2: Testing login with new credentials...")
                login_data = {
                    "email": test_user['email'],
                    "password": test_user['password']
                }
                
                response = await client.post(
                    "http://localhost:8001/api/login",
                    json=login_data
                )
                
                print(f"   Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    token = data.get('access_token')
                    print(f"   ✅ Login successful!")
                    print(f"   Token: {token[:30]}...")
                    
                    # Step 3: Get profile
                    print("\n👤 Step 3: Fetching user profile...")
                    response = await client.get(
                        "http://localhost:8001/api/profile",
                        headers={"Authorization": f"Bearer {token}"}
                    )
                    
                    if response.status_code == 200:
                        profile = response.json()
                        print(f"   ✅ Profile retrieved!")
                        print(f"   Username: {profile.get('username')}")
                        print(f"   Email: {profile.get('email')}")
                        print(f"   Bankroll: ${profile.get('bankroll')}")
                        
                        print("\n" + "="*60)
                        print("✅ REGISTRATION & LOGIN WORKING!")
                        print("="*60)
                    else:
                        print(f"   ❌ Error: {response.status_code}")
                else:
                    print(f"   ❌ Login failed: {response.text}")
            else:
                print(f"   ❌ Registration failed!")
                print(f"   Response: {response.text}")
                
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_registration())
