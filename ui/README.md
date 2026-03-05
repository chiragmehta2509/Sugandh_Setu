# SugandhSetu UI

Web interface for the SugandhSetu Agricultural Waste Analysis Platform.

## Tech Stack

- **Framework**: React 18
- **Build Tool**: Vite 5
- **Routing**: React Router v6
- **State Management**: Zustand
- **HTTP Client**: Axios
- **Styling**: CSS Modules

## Project Structure

```
ui/
├── src/
│   ├── components/      # Reusable UI components
│   ├── pages/          # Page components
│   ├── services/       # API service modules
│   ├── stores/         # Zustand state stores
│   ├── hooks/          # Custom React hooks
│   ├── utils/          # Utility functions
│   ├── styles/         # Global styles
│   ├── App.jsx         # Main app component
│   └── main.jsx        # Entry point
├── public/             # Static assets
├── index.html          # HTML template
├── vite.config.js      # Vite configuration
└── package.json        # Dependencies
```

## Getting Started

### Prerequisites

- Node.js 18+ and npm

### Installation

```bash
cd ui
npm install
```

### Environment Configuration

Copy `.env.example` to `.env.development`:

```bash
cp .env.example .env.development
```

Update the environment variables as needed:

```env
VITE_API_BASE_URL=http://localhost:5000/api/v1
VITE_API_TIMEOUT=30000
VITE_ENV=development
```

### Development

Start the development server:

```bash
npm run dev
```

The application will be available at `http://localhost:3000`.

### Build

Build for production:

```bash
npm run build
```

The built files will be in the `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

## Features

### Implemented

- ✅ React + Vite setup with fast HMR
- ✅ React Router for navigation
- ✅ Zustand for state management
- ✅ Axios API client with interceptors
- ✅ Authentication flow (login/logout)
- ✅ Protected routes
- ✅ Role-based access control
- ✅ API services for auth, reports, validation
- ✅ Custom hooks (useAuth)
- ✅ Utility functions (validators, formatters)
- ✅ Basic styling and responsive design

### To Be Implemented

- Image upload interface
- GPS location capture
- Analysis results display
- Report viewing and generation
- Feedback and rating UI
- Error handling and notifications
- Accessibility features
- Performance optimizations
- Component tests

## API Integration

The UI communicates with the backend REST API at `/api/v1/`:

- **Authentication**: `/auth/login`, `/auth/logout`, `/auth/validate`
- **Reports**: `/reports/analysis`, `/reports/activity`, `/reports/environmental`
- **Validation**: `/validate/image`, `/validate/gps`
- **Health**: `/health`

## State Management

### Auth Store

Manages authentication state using Zustand with persistence:

- User information
- Session token
- Authentication status
- User roles and permissions

## Performance Targets

- Initial load: <2s on 3G networks
- Bundle size: <500KB (gzipped)
- Code splitting for route-based lazy loading
- Optimized assets (WebP images, compression)

## Browser Support

- Chrome/Edge (latest 2 versions)
- Firefox (latest 2 versions)
- Safari (latest 2 versions)
- Mobile browsers (iOS Safari, Chrome Android)

## Contributing

Follow the existing code structure and conventions:

- Use functional components with hooks
- Keep components small and focused
- Use meaningful variable and function names
- Add comments for complex logic
- Ensure responsive design for mobile devices
