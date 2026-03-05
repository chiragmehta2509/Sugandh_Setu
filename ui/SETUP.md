# Quick Setup Guide

## Prerequisites

- Node.js 18+ and npm
- Backend API running at `http://localhost:5000`

## Installation Steps

### 1. Install Dependencies

```bash
cd ui
npm install
```

This will install:
- React 18.2.0
- React Router DOM 6.20.0
- Zustand 4.4.7 (state management)
- Axios 1.6.2 (HTTP client)
- Vite 5.0.8 (build tool)
- ESLint and plugins

### 2. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env.development
```

Update `.env.development` if needed:

```env
VITE_API_BASE_URL=http://localhost:5000/api/v1
VITE_API_TIMEOUT=30000
VITE_ENV=development
VITE_ENABLE_ANALYTICS=false
```

### 3. Start Development Server

```bash
npm run dev
```

The application will start at `http://localhost:3000`.

### 4. Verify Setup

1. Open `http://localhost:3000` in your browser
2. You should see the login page
3. Try logging in with valid credentials from the backend
4. After successful login, you'll be redirected to the dashboard

## Available Scripts

- `npm run dev` - Start development server with hot reload
- `npm run build` - Build for production
- `npm run preview` - Preview production build locally
- `npm run lint` - Run ESLint to check code quality

## Project Structure

```
ui/
├── src/
│   ├── components/      # Reusable UI components
│   ├── pages/          # Page components (routes)
│   ├── services/       # API service modules
│   ├── stores/         # Zustand state stores
│   ├── hooks/          # Custom React hooks
│   ├── utils/          # Utility functions
│   ├── styles/         # Global styles
│   ├── App.jsx         # Main app with routing
│   └── main.jsx        # Entry point
├── index.html          # HTML template
├── vite.config.js      # Vite configuration
└── package.json        # Dependencies
```

## Key Features

### ✅ Implemented

- React + Vite setup with fast HMR
- React Router for navigation
- Zustand for state management with persistence
- Axios API client with interceptors
- Authentication flow (login/logout)
- Protected routes with auto-redirect
- Role-based access control
- API services for auth, reports, validation
- Custom hooks (useAuth)
- Utility functions (validators, formatters)
- Basic styling and responsive design
- Error boundary for crash recovery

### 🔲 To Be Implemented

- Image upload interface
- GPS location capture
- Analysis results display
- Report viewing and generation UI
- Feedback and rating UI
- Toast notifications
- Accessibility features
- Performance optimizations
- Component tests

## Troubleshooting

### Port Already in Use

If port 3000 is already in use, Vite will automatically try the next available port (3001, 3002, etc.).

### API Connection Issues

1. Ensure the backend is running at `http://localhost:5000`
2. Check the `VITE_API_BASE_URL` in `.env.development`
3. Verify CORS is configured on the backend

### Build Errors

1. Delete `node_modules` and `package-lock.json`
2. Run `npm install` again
3. Clear Vite cache: `rm -rf node_modules/.vite`

### Session Not Persisting

The auth store uses localStorage for persistence. Check:
1. Browser localStorage is enabled
2. No browser extensions blocking storage
3. Not in private/incognito mode

## Next Steps

1. **Implement Image Upload**: Create upload component in `src/components/`
2. **Add GPS Integration**: Integrate browser geolocation API
3. **Build Analysis Display**: Create results visualization components
4. **Add Report Viewing**: Implement report list and preview
5. **Implement Feedback**: Create rating and feedback form
6. **Add Notifications**: Implement toast notification system
7. **Optimize Performance**: Add code splitting and lazy loading
8. **Write Tests**: Set up Vitest and write component tests

## Resources

- [React Documentation](https://react.dev/)
- [Vite Documentation](https://vitejs.dev/)
- [React Router Documentation](https://reactrouter.com/)
- [Zustand Documentation](https://github.com/pmndrs/zustand)
- [Axios Documentation](https://axios-http.com/)

## Support

For issues or questions:
1. Check the README.md for detailed documentation
2. Review PROJECT_STRUCTURE.md for architecture details
3. Consult the backend API documentation for endpoint details
