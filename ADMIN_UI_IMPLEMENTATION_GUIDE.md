# Admin Dashboard UI Implementation Guide

## Overview

This guide will walk you through implementing the complete admin-side user interface for the SugandhSetu platform. The admin dashboard allows administrators to monitor platform statistics, manage collection centers, handle events and gallery, and view engagement metrics.

## Architecture

The admin interface consists of 5 main sections:
1. **Platform Statistics Dashboard** - Overview of platform metrics
2. **Engagement Metrics** - User engagement analytics with charts
3. **Collection Center Management** - CRUD operations for collection centers
4. **Events Management** - Create, edit, delete events
5. **Gallery Management** - Upload, manage gallery images

## Step-by-Step Implementation

### ✅ Step 1: Platform Statistics Dashboard (COMPLETED)

**Files Created:**
- `ui/src/pages/admin/AdminDashboardPage.jsx` - Main admin dashboard
- `ui/src/pages/admin/AdminDashboardPage.css` - Dashboard styles
- `ui/src/components/admin/PlatformStatistics.jsx` - Statistics component
- `ui/src/components/admin/PlatformStatistics.css` - Statistics styles

**Features:**
- Real-time platform statistics (users, waste, points, centers, DAU)
- Recent submissions table (last 10)
- Auto-refresh every 60 seconds
- Navigation to other admin sections

**What to do next:** Test the dashboard by running the app and navigating to `/admin/dashboard`

---

### Step 2: Engagement Metrics Page

**Task:** Create engagement analytics with Chart.js visualizations

**Files to Create:**
1. `ui/src/pages/admin/EngagementMetricsPage.jsx`
2. `ui/src/pages/admin/EngagementMetricsPage.css`
3. `ui/src/components/admin/EngagementMetrics.jsx`
4. `ui/src/components/admin/EngagementMetrics.css`

**Features to Implement:**
- Daily Active Users (DAU) line chart for past 30 days
- Average submissions per user metric
- User retention rate display
- Average time between submissions
- Users by points tier bar chart (0-100, 101-500, 501-1000, 1001+)
- Date range filter

**API Integration:**
```javascript
import * as statisticsAPI from '../../services/statisticsAPI';

// Fetch engagement metrics
const metrics = await statisticsAPI.getEngagementMetrics(startDate, endDate);
```

**Chart.js Setup:**
```javascript
import { Line, Bar } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend
);
```

---

### Step 3: Collection Center Management

**Task:** Create CRUD interface for collection centers

**Files to Create:**
1. `ui/src/pages/admin/CollectionCenterManagementPage.jsx`
2. `ui/src/pages/admin/CollectionCenterManagementPage.css`
3. `ui/src/components/admin/CenterForm.jsx`
4. `ui/src/components/admin/CenterForm.css`
5. `ui/src/components/admin/BulkImport.jsx`
6. `ui/src/components/admin/BulkImport.css`

**Features to Implement:**
- List all collection centers with search
- Sorting by name, creation date, distance
- Create new center form with validation
- Edit existing center
- Delete center (with confirmation)
- Bulk CSV import with validation
- GPS coordinate validation (India bounds: lat 8-37, lon 68-97)
- Contact number format validation

**Form Fields:**
- Name (required)
- Address (required)
- Contact Number (required, format validation)
- Latitude (required, 8-37 range)
- Longitude (required, 68-97 range)
- Operating Hours (required)

**CSV Format for Bulk Import:**
```
name,address,contact_number,latitude,longitude,operating_hours
"Center Name","Full Address","+91XXXXXXXXXX",12.9716,77.5946,"9 AM - 6 PM"
```

**API Integration:**
```javascript
import * as collectionCentersAPI from '../../services/collectionCentersAPI';

// CRUD operations
await collectionCentersAPI.createCenter(centerData);
await collectionCentersAPI.updateCenter(centerId, centerData);
await collectionCentersAPI.deleteCenter(centerId);
await collectionCentersAPI.bulkImport(csvFile);
```

---

### Step 4: Events Management

**Task:** Create interface to manage events calendar

**Files to Create:**
1. `ui/src/pages/admin/EventManagementPage.jsx`
2. `ui/src/pages/admin/EventManagementPage.css`
3. `ui/src/components/admin/EventForm.jsx`
4. `ui/src/components/admin/EventForm.css`

**Features to Implement:**
- List all events (past and upcoming)
- Visual distinction for past events
- Create new event form
- Edit existing event
- Delete event (with confirmation)
- Date validation
- Contact info field for registration

**Form Fields:**
- Title (required)
- Description (required)
- Event Date (required, date picker)
- Contact Info (optional)

**API Integration:**
```javascript
import * as eventsAPI from '../../services/eventsAPI';

// CRUD operations
await eventsAPI.createEvent(eventData);
await eventsAPI.updateEvent(eventId, eventData);
await eventsAPI.deleteEvent(eventId);
```

---

### Step 5: Gallery Management

**Task:** Create interface to manage photo gallery

**Files to Create:**
1. `ui/src/pages/admin/GalleryManagementPage.jsx`
2. `ui/src/pages/admin/GalleryManagementPage.css`
3. `ui/src/components/admin/ImageUploadForm.jsx`
4. `ui/src/components/admin/ImageUploadForm.css`

**Features to Implement:**
- List all gallery images with thumbnails
- Upload new image with preview
- Edit image caption
- Manage display order (drag-and-drop or number input)
- Delete image (with confirmation)
- Image optimization for web display
- File size validation (max 5MB)
- File type validation (JPEG, PNG, WebP)

**Form Fields:**
- Image File (required, file input with preview)
- Caption (optional)
- Display Order (number, default: 0)

**API Integration:**
```javascript
import * as galleryAPI from '../../services/galleryAPI';

// Upload and manage
await galleryAPI.uploadImage(imageFile, caption, displayOrder);
await galleryAPI.deleteImage(imageId);
```

---

## Common Components to Create

### 1. Admin Layout Component

**File:** `ui/src/components/admin/AdminLayout.jsx`

**Features:**
- Admin navigation sidebar
- Header with admin user info
- Logout button
- Breadcrumbs
- Consistent layout across all admin pages

### 2. Confirmation Dialog

**File:** `ui/src/components/admin/ConfirmDialog.jsx`

**Features:**
- Reusable confirmation modal
- Custom message
- Confirm/Cancel buttons
- Used for delete operations

### 3. Form Validation Utilities

**File:** `ui/src/utils/adminValidators.js`

**Validators:**
```javascript
export const validateGPSCoordinates = (lat, lon) => {
  // India bounds: lat 8-37, lon 68-97
  if (lat < 8 || lat > 37) return false;
  if (lon < 68 || lon > 97) return false;
  return true;
};

export const validateContactNumber = (number) => {
  // Indian phone number format
  const regex = /^(\+91)?[6-9]\d{9}$/;
  return regex.test(number);
};

export const validateImageFile = (file) => {
  const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
  const maxSize = 5 * 1024 * 1024; // 5MB
  
  if (!validTypes.includes(file.type)) {
    return { valid: false, error: 'Invalid file type' };
  }
  
  if (file.size > maxSize) {
    return { valid: false, error: 'File too large (max 5MB)' };
  }
  
  return { valid: true };
};
```

---

## Security Considerations

### Admin Authentication

All admin pages must check for admin role:

```javascript
import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import useAuthStore from '../../stores/authStore';

const AdminPage = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();

  useEffect(() => {
    // Check if user is admin
    if (!user || user.role !== 'admin') {
      navigate('/login');
    }
  }, [user, navigate]);

  // Rest of component...
};
```

### Session Timeout

Admin sessions timeout after 30 minutes of inactivity. Implement session check:

```javascript
useEffect(() => {
  const checkSession = () => {
    const lastActivity = localStorage.getItem('lastActivity');
    const now = Date.now();
    const thirtyMinutes = 30 * 60 * 1000;

    if (now - lastActivity > thirtyMinutes) {
      // Session expired
      logout();
      navigate('/login');
    }
  };

  const interval = setInterval(checkSession, 60000); // Check every minute
  return () => clearInterval(interval);
}, []);
```

### Audit Logging

All admin actions should be logged (handled by backend):
- Timestamp
- User ID
- Action performed
- IP address
- Resource affected

---

## Styling Guidelines

### Color Scheme
- Primary: `#4caf50` (Green)
- Secondary: `#2196f3` (Blue)
- Success: `#2e7d32` (Dark Green)
- Warning: `#f57c00` (Orange)
- Error: `#d32f2f` (Red)
- Background: `#f5f5f5` (Light Gray)
- Text: `#333` (Dark Gray)

### Typography
- Headings: `font-weight: 600`
- Body: `font-size: 14px`
- Labels: `font-size: 12px, color: #666`

### Spacing
- Section padding: `24px`
- Card padding: `20px`
- Gap between elements: `16px`
- Small gap: `8px`

### Responsive Breakpoints
- Mobile: `< 768px`
- Tablet: `768px - 1024px`
- Desktop: `> 1024px`

---

## Testing Checklist

### For Each Admin Page:

- [ ] Admin authentication required
- [ ] Session timeout enforced (30 minutes)
- [ ] All CRUD operations work correctly
- [ ] Form validation works
- [ ] Error messages display properly
- [ ] Success messages display
- [ ] Loading states show during API calls
- [ ] Responsive on mobile/tablet/desktop
- [ ] Keyboard navigation works
- [ ] Screen reader accessible
- [ ] Auto-refresh works (where applicable)
- [ ] Audit logging occurs (check backend logs)

---

## Next Steps

1. **Complete Step 2**: Implement Engagement Metrics page with charts
2. **Complete Step 3**: Implement Collection Center Management
3. **Complete Step 4**: Implement Events Management
4. **Complete Step 5**: Implement Gallery Management
5. **Create Common Components**: AdminLayout, ConfirmDialog, validators
6. **Add Routing**: Update App.jsx with admin routes
7. **Test Everything**: Run through testing checklist
8. **Document**: Create admin user guide

---

## Quick Start Commands

```bash
# Navigate to UI directory
cd ui

# Install dependencies (if not already done)
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

---

## Useful Resources

- **Chart.js Documentation**: https://www.chartjs.org/docs/latest/
- **React Router v6**: https://reactrouter.com/en/main
- **Zustand State Management**: https://github.com/pmndrs/zustand
- **Form Validation**: Use built-in HTML5 validation + custom validators

---

## Support

If you encounter issues:
1. Check browser console for errors
2. Verify API endpoints are working (use browser DevTools Network tab)
3. Check authentication token is valid
4. Verify admin role is set correctly in database
5. Review backend logs for API errors

---

## Summary

You now have:
- ✅ Admin Dashboard with Platform Statistics (Step 1 - COMPLETE)
- 📋 Clear guide for Steps 2-5
- 📋 Common components to create
- 📋 Security guidelines
- 📋 Styling guidelines
- 📋 Testing checklist

Follow the steps in order, and you'll have a complete admin interface!
