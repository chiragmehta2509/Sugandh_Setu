# UI Project Structure

## Overview

This document describes the complete structure of the SugandhSetu UI project.

## Directory Structure

```
ui/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── Button.jsx       # Button component
│   │   ├── Loading.jsx      # Loading spinner component
│   │   ├── ErrorBoundary.jsx # Error boundary for crash recovery
│   │   └── Layout.jsx       # Main layout with navigation
│   │
│   ├── pages/              # Page components (routes)
│   │   ├── LoginPage.jsx   # Login page
│   │   ├── DashboardPage.jsx # Main dashboard
│   │   ├── AnalysisPage.jsx  # Analysis interface (placeholder)
│   │   └── ReportsPage.jsx   # Reports interface (placeholder)
│   │
│   ├── services/           # API service modules
│   │   ├── api.js          # Axios client with interceptors
│   │   ├── authService.js  # Authentication API calls
│   │   ├── reportService.js # Report generation API calls
│   │   ├── validationService.js # Validation API calls
│   │   └── healthService.js # Health check API calls
│   │
│   ├── stores/             # Zustand state stores
│   │   └── authStore.js    # Authentication state management
│   │
│   ├── hooks/              # Custom React hooks
│   │   └── useAuth.js      # Authentication hook
│   │
│   ├── utils/              # Utility functions
│   │   ├── validators.js   # Input validation functions
│   │   ├── formatters.js   # Data formatting functions
│   │   └── constants.js    # Application constants
│   │
│   ├── styles/             # Global styles
│   │   └── index.css       # Main stylesheet
│   │
│   ├── App.jsx             # Main app component with routing
│   └── main.jsx            # Entry point
│
├── public/                 # Static assets (to be added)
│
├── .env.example            # Environment variables template
├── .env.development        # Development environment config
├── .eslintrc.cjs           # ESLint configuration
├── .gitignore              # Git ignore rules
├── index.html              # HTML template
├── package.json            # Dependencies and scripts
├── vite.config.js          # Vite configuration
├── README.md               # Project documentation
└── PROJECT_STRUCTURE.md    # This file
```

## Key Files

### Configuration Files

- **vite.config.js**: Vite build configuration with proxy, optimization, and code splitting
- **.eslintrc.cjs**: ESLint rules for code quality
- **package.json**: Dependencies and npm scripts
- **.env.example**: Template for environment variables

### Entry Points

- **index.html**: HTML template with root div
- **src/main.jsx**: React app initialization with ErrorBoundary
- **src/App.jsx**: Main app component with React Router setup

### Core Components

- **src/components/Layout.jsx**: Main layout with sidebar navigation
- **src/components/ErrorBoundary.jsx**: Error boundary for crash recovery
- **src/components/Loading.jsx**: Loading spinner component
- **src/components/Button.jsx**: Reusable button component

### Pages

- **src/pages/LoginPage.jsx**: Login form with authentication
- **src/pages/DashboardPage.jsx**: Main dashboard with user info
- **src/pages/AnalysisPage.jsx**: Placeholder for analysis interface
- **src/pages/ReportsPage.jsx**: Placeholder for reports interface

### State Management

- **src/stores/authStore.js**: Zustand store for authentication state with persistence

### API Services

- **src/services/api.js**: Axios client with request/response interceptors
- **src/services/authService.js**: Authentication endpoints (login, logout, validate)
- **src/services/reportService.js**: Report generation endpoints
- **src/services/validationService.js**: Validation endpoints (image, GPS)
- **src/services/healthService.js**: Health check endpoint

### Hooks

- **src/hooks/useAuth.js**: Custom hook for authentication logic

### Utilities

- **src/utils/validators.js**: Client-side validation functions
- **src/utils/formatters.js**: Data formatting utilities
- **src/utils/constants.js**: Application constants (roles, permissions, etc.)

### Styles

- **src/styles/index.css**: Global CSS with variables and component styles

## Features Implemented

### ✅ Core Infrastructure
- React 18 with Vite 5
- React Router v6 for navigation
- Zustand for state management with persistence
- Axios for API communication
- ESLint for code quality

### ✅ Authentication
- Login page with form validation
- Session token management
- Protected routes
- Auto-redirect on session expiry
- Logout functionality

### ✅ State Management
- Auth store with Zustand
- Persistent session storage
- Role-based permission checking

### ✅ API Integration
- Axios client with interceptors
- Authentication service
- Report service
- Validation service
- Health check service
- Automatic token injection
- Error handling

### ✅ Routing
- Public routes (login)
- Protected routes (dashboard, analysis, reports)
- Auto-redirect for unauthenticated users
- Role-based navigation

### ✅ UI Components
- Layout with navigation
- Error boundary
- Loading component
- Button component
- Responsive design

### ✅ Utilities
- Input validators (email, username, password, image, GPS, rating, feedback)
- Data formatters (date, time, file size, currency)
- Constants (roles, permissions, validation rules)

## Next Steps

The following features are planned but not yet implemented:

### 🔲 Image Upload Interface
- Drag-and-drop upload
- Image preview
- Progress indicator
- Client-side validation
- Batch upload support

### 🔲 GPS Location Capture
- Map integration
- Geolocation API
- Manual coordinate entry
- Location accuracy indicator

### 🔲 Analysis Results Display
- Waste classification display
- Fragrance score visualization
- Economic projection charts
- Environmental impact metrics
- Export functionality
- Multilingual support

### 🔲 Report Viewing
- Report list with filtering
- Report preview
- Download in multiple formats
- Pagination

### 🔲 Feedback Interface
- Star rating component
- Feedback form
- Character counter
- Submission confirmation

### 🔲 Error Handling
- Toast notifications
- Offline detection
- Loading states
- Inline validation errors

### 🔲 Accessibility
- ARIA labels
- Keyboard navigation
- Focus management
- High contrast mode
- WCAG AA compliance

### 🔲 Performance Optimization
- Code splitting
- Lazy loading
- Image optimization
- Service worker
- Bundle size optimization

### 🔲 Testing
- Unit tests (Vitest)
- Integration tests
- E2E tests (Playwright)
- Accessibility tests

## Development Workflow

1. **Install dependencies**: `npm install`
2. **Start dev server**: `npm run dev`
3. **Build for production**: `npm run build`
4. **Preview production**: `npm run preview`
5. **Lint code**: `npm run lint`

## Environment Variables

Required environment variables (see `.env.example`):

- `VITE_API_BASE_URL`: Backend API base URL
- `VITE_API_TIMEOUT`: API request timeout in milliseconds
- `VITE_ENV`: Environment name (development/production)
- `VITE_ENABLE_ANALYTICS`: Enable/disable analytics

## API Endpoints

The UI integrates with the following backend endpoints:

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/validate` - Validate session token
- `POST /api/v1/auth/refresh` - Refresh session

### Reports
- `POST /api/v1/reports/analysis` - Generate analysis report
- `POST /api/v1/reports/activity` - Generate activity report
- `POST /api/v1/reports/environmental` - Generate environmental report
- `GET /api/v1/reports/download/:id` - Download report

### Validation
- `POST /api/v1/validate/image` - Validate image upload
- `POST /api/v1/validate/gps` - Validate GPS coordinates

### Health
- `GET /api/v1/health` - System health check

## Performance Targets

- **Initial load**: <2s on 3G networks
- **Bundle size**: <500KB (gzipped)
- **Time to Interactive**: <3s
- **First Contentful Paint**: <1.5s

## Browser Support

- Chrome/Edge (latest 2 versions)
- Firefox (latest 2 versions)
- Safari (latest 2 versions)
- Mobile browsers (iOS Safari, Chrome Android)
