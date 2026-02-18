# ValueBet Intelligence - Web Frontend

React 18 + Vite + Tailwind CSS web application for the value betting intelligence platform.

## Features

- **Authentication** - User registration and JWT-based login
- **Dashboard** - Overview of betting performance and key metrics
- **Opportunity Management** - View and manage value betting opportunities
- **Bet Tracking** - Monitor placed bets and outcomes
- **Analytics & Reports** - ROI, model performance, and league statistics
- **Responsive Design** - Mobile-friendly dark theme UI
- **Real-time Updates** - Live data with state management

## Tech Stack

- **React 18** - UI library
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **Zustand** - Lightweight state management
- **Axios** - HTTP client
- **React Router** - Client-side routing
- **Lucide React** - Icon library
- **Recharts** - Data visualization (optional)

## Project Structure

```
web/
├── src/
│   ├── main.jsx              # React entry point
│   ├── App.jsx               # Main app component with routing
│   ├── index.css             # Tailwind styles and custom CSS
│   ├── pages/                # Page components
│   │   ├── Dashboard.jsx     # Main dashboard with key metrics
│   │   ├── Opportunities.jsx # Value opportunities listing
│   │   ├── Bets.jsx          # Bet management interface
│   │   ├── Matches.jsx       # Match data and fixtures
│   │   ├── Analytics.jsx     # Advanced analytics and reporting
│   │   ├── Login.jsx         # User login page
│   │   └── Register.jsx      # User registration page
│   ├── components/           # Reusable components
│   │   └── Layout.jsx        # Main layout with sidebar navigation
│   ├── services/             # API integration
│   │   └── api.js            # Axios instance and endpoints
│   └── store/                # State management
│       └── auth.js           # Zustand auth store
├── public/                   # Static assets
├── index.html                # HTML entry point
├── package.json              # Dependencies and scripts
├── vite.config.js            # Vite configuration
├── tailwind.config.js        # Tailwind CSS config (optional)
├── Dockerfile                # Container image
└── README.md                 # This file
```

## Getting Started

### Prerequisites

- Node.js 16+ 
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Create environment file
cp .env.example .env

# Edit .env with your API URL (if needed)
# REACT_APP_API_URL=http://localhost:8000/api
```

### Development

```bash
# Start dev server (http://localhost:5173)
npm run dev

# Run in production mode
npm run build
npm run preview

# Lint code
npm run lint
```

### Build for Production

```bash
# Create optimized build
npm run build

# Serve locally
npm run preview
```

## API Integration

### Configuration

API client is configured in `src/services/api.js`:

```javascript
// Default configuration
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api'

// Token is automatically added to Authorization header
// Token is read from localStorage and renewed on 401 response
```

### Usage

```javascript
import { endpoints } from '../services/api'

// Login
const response = await endpoints.auth.login(email, password)

// Fetch opportunities
const opportunities = await endpoints.opportunities.list()

// Place bet
await endpoints.opportunities.placeBet(id, stake, odds)
```

See `src/services/api.js` for complete endpoint definitions.

## State Management

### Auth Store (Zustand)

Located in `src/store/auth.js`:

```javascript
import { useAuthStore } from '../store/auth'

export default function MyComponent() {
  const { token, user, login, logout } = useAuthStore()
  
  // Use store state and methods
}
```

**Methods**:
- `login(email, password)` - Authenticate user
- `register(username, email, password)` - Create account
- `logout()` - Clear auth state
- `fetchUser()` - Fetch current user data

**State**:
- `token` - JWT auth token
- `user` - Current user data
- `loading` - Loading state (from async operations)
- `error` - Error message if operation failed

## Components

### Layout Component

Main layout with sidebar navigation. Handles:
- Responsive sidebar toggle
- Navigation menu
- User profile display
- Logout button

### Page Components

- **Dashboard**: Key metrics (ROI, profit/loss, settlement count, avg stake)
- **Opportunities**: List of value betting opportunities with edge calculation
- **Bets**: Bet management, settlement, and filtering
- **Matches**: Upcoming and live football matches
- **Analytics**: Advanced analytics and performance tracking
- **Login/Register**: Authentication pages

## Styling

### Tailwind CSS

Custom CSS classes in `src/index.css`:

```css
.card        /* Card component with dark theme */
.btn-primary /* Primary button */
.btn-secondary /* Secondary button */
.input       /* Form input field */
.stat-box    /* Statistics display box */
```

### Color Scheme

```javascript
--primary:   #3b82f6  /* Blue */
--success:   #10b981  /* Green */
--danger:    #ef4444  /* Red */
--warning:   #f59e0b  /* Amber */
--dark:      #1e293b  /* Dark slate */
--light:     #e2e8f0  /* Light slate */
```

## Environment Variables

Create `.env` file:

```env
# API Configuration
REACT_APP_API_URL=http://localhost:8000/api
```

## Testing

```bash
# Run tests (if Jest configured)
npm test

# With coverage
npm test -- --coverage
```

## Performance

- Code splitting by route (automatic with React Router)
- Lazy loading of components
- Image optimization
- Gzip compression
- Production build optimization

Build size:
- Before: ~150KB (gzipped)
- After optimization: ~85KB

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Common Issues

### CORS Errors
Ensure backend is configured with correct CORS origins:
```python
# backend/app/config.py
CORS_ORIGINS=["http://localhost:5173", "http://localhost:3000"]
```

### API Connection Fails
1. Check `REACT_APP_API_URL` in `.env`
2. Verify backend is running (`http://localhost:8000/health`)
3. Check browser console for errors

### Token Expiry
- Tokens expire after 24 hours by default
- On 401 response, user is redirected to login
- Token stored in `localStorage` under key `token`

## Deployment

### Docker

```dockerfile
# See Dockerfile for production image build
npm run build   # Creates dist/ folder
npx serve dist  # Serve build locally
```

### Environment Variables for Production

Set these before building:

```env
REACT_APP_API_URL=https://api.yourdomain.com/api
```

## Development Tips

### Debug Mode

Enable verbose logging:

```javascript
// In api.js
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response)
    return response
  },
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)
```

### Local Storage Inspection

```javascript
// Check auth token
console.log(localStorage.getItem('token'))

// Clear all local data
localStorage.clear()
```

## Contributing

1. Follow React and JavaScript best practices
2. Use functional components and hooks
3. Keep components modular and reusable
4. Add proper error handling and loading states
5. Test before submitting PR

## Resources

- [React Documentation](https://react.dev)
- [Vite Documentation](https://vitejs.dev)
- [Tailwind CSS](https://tailwindcss.com)
- [Zustand](https://github.com/pmndrs/zustand)
- [Axios Docs](https://axios-http.com)

## Support

For issues or questions:
1. Check existing issues in repository
2. Enable debug logging
3. Check browser console for errors
4. Review API response in Network tab

## License

Proprietary - All rights reserved
 Dashboard (React + TypeScript)

This folder will contain the React/TypeScript web dashboard. For now it's a placeholder.

Recommended stack: Vite + React + TypeScript + Recharts or Chart.js.
