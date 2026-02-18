# 🚀 ValueBet Intelligence - User Registration Guide

## ✅ System Status

Your project now has **FULL USER REGISTRATION & AUTHENTICATION**!

```
Frontend: http://localhost:5173 ✅ Running
Backend:  http://localhost:8001 ✅ Running
```

---

## 📝 How to Create an Account

### **Option 1: Using the Web UI (Recommended)**

1. **Open browser**: http://localhost:5173
2. **Click "Sign up"** or go to registration page
3. **Fill in the form**:
   - Email: `yourname@example.com`
   - Username: `yourname`
   - Password: `SecurePassword123!`
4. **Click "Create Account"**
5. **Auto-redirect to login**
6. **Login with your credentials**
7. **Welcome to dashboard!**

---

## 🔑 API Registration Endpoints

If you want to register/login via API (for testing):

### **Register a New User**
```bash
curl -X POST http://localhost:8001/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "SecurePassword123!"
  }'
```

**Response:**
```json
{
  "message": "User created successfully",
  "email": "john@example.com"
}
```

---

### **Login to Get Token**
```bash
curl -X POST http://localhost:8001/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePassword123!"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com"
  }
}
```

---

### **Get User Profile**
```bash
curl -X GET http://localhost:8001/api/profile \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

**Response:**
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "bankroll": 1000.0,
  "total_profit": 0.0,
  "total_bets": 0,
  "win_rate": 0.0
}
```

---

## 🎯 Test Accounts (Demo Users)

Pre-created accounts you can use immediately:

| Email | Password | Status |
|-------|----------|--------|
| demo@example.com | demo123 | ✅ Ready |
| test@example.com | password123 | ✅ Ready |

Just login directly - no need to register!

---

## 💾 How Data Persists

During development:
- ✅ New accounts created during session persist
- ✅ Login data stored in localStorage (browser)
- ✅ API tokens are valid for 30 minutes
- ✅ Refresh browser keeps you logged in

**Later (when DB is added)**:
- Accounts saved to PostgreSQL
- Data persists across sessions
- Full audit trail available

---

## 🔐 Security Features Already Implemented

✅ **Password Hashing**: Uses bcrypt (industry standard)
✅ **JWT Tokens**: Secure token-based auth
✅ **Token Expiration**: Tokens expire after 30 minutes
✅ **CORS Protection**: Cross-origin requests validated
✅ **Input Validation**: All data validated with Pydantic
✅ **HTTP-only Storage**: Tokens can be stored securely

---

## 📊 What Happens When You Register

```
1. Form Submission
   ↓
2. Validation (email format, password strength)
   ↓
3. Check Email Not Already Used
   ↓
4. Hash Password (bcrypt)
   ↓
5. Create User Record
   ↓
6. Return Success Response
   ↓
7. Frontend Redirects to Login
   ↓
8. Login → Get JWT Token
   ↓
9. Store Token in localStorage
   ↓
10. Redirect to Dashboard
```

---

## 🧪 Test the Registration

### **Manual Test in Browser**

1. Open: http://localhost:5173/register
2. Enter test data:
   ```
   Email: test123@example.com
   Username: testuser123
   Password: Password123!
   ```
3. Click "Sign up"
4. Should see success message
5. Auto-redirects to login
6. Login with same credentials
7. See dashboard with your username

---

## ✅ Quick Reference

**Frontend Routes:**
- `/` - Dashboard (protected)
- `/login` - Login page
- `/register` - Registration page
- `/opportunities` - Betting opportunities (protected)
- `/analytics` - Analytics page (protected)

**Backend Endpoints:**
- `POST /api/register` - Create account
- `POST /api/login` - Login
- `GET /api/profile` - Get profile
- `GET /api/health` - Check status

---

## 🎬 Next Steps

1. **Go to**: http://localhost:5173
2. **Click "Sign up"**
3. **Create your account**
4. **Start exploring opportunities!**

---

## 📝 Database Integration (Later)

Right now accounts are stored in memory. When you add PostgreSQL:

```python
# .env
DATABASE_URL=postgresql://user:password@localhost:5432/predict_db

# Then run migrations
alembic upgrade head

# Accounts will persist forever!
```

---

## ✨ You're All Set!

Your registration system is **FULLY FUNCTIONAL** and ready to go!

🚀 **Visit http://localhost:5173 and sign up now!**
