# Admin Dashboard - Execution Steps

## Quick Overview

You need to complete **4 main admin pages**:
1. ✅ Platform Statistics (DONE)
2. ⏳ Engagement Metrics
3. ⏳ Collection Center Management
4. ⏳ Events & Gallery Management

---

## STEP 1: Complete Engagement Metrics Page

### Files to Create:

**1. Create the Engagement Metrics Page**
```bash
# File: ui/src/pages/admin/EngagementMetricsPage.jsx
```

**2. Create the CSS**
```bash
# File: ui/src/pages/admin/EngagementMetricsPage.css
```

### What to Include:

**Page Structure:**
- Header with title "Engagement Metrics"
- Date range filter (start date, end date)
- 4 metric cards:
  - Average submissions per user
  - User retention rate
  - Average time between submissions
  - Daily Active Users (last value)
- DAU Line Chart (past 30 days)
- Users by Points Tier Bar Chart

**Code Template:**
```jsx
import { useEffect, useState } from 'react';
import { Line, Bar } from 'react-chartjs-2';
import useAdminStore from '../../stores/adminStore';
import api from '../../services/api';

const EngagementMetricsPage = () => {
  const { engagementMetrics, loading, fetchEngagementMetrics } = useAdminStore();
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');

  useEffect(() => {
    fetchEngagementMetrics(api, startDate, endDate);
  }, [startDate, endDate]);

  // Chart configurations
  const dauChartData = {
    labels: engagementMetrics?.dau_timeline?.map(d => d.date) || [],
    datasets: [{
      label: 'Daily Active Users',
      data: engagementMetrics?.dau_timeline?.map(d => d.count) || [],
      borderColor: '#4caf50',
      tension: 0.4
    }]
  };

  const tierChartData = {
    labels: ['0-100', '101-500', '501-1000', '1001+'],
    datasets: [{
      label: 'Users',
      data: engagementMetrics?.users_by_tier || [0, 0, 0, 0],
      backgroundColor: ['#e3f2fd', '#90caf9', '#42a5f5', '#1976d2']
    }]
  };

  return (
    <div className="engagement-metrics-page">
      {/* Add your UI here */}
    </div>
  );
};
```

**Run this command to mark task as in progress:**
```bash
# Mark task 41 as in progress in tasks.md
```

---

## STEP 2: Collection Center Management

### Files to Create:

**1. Main Management Page**
```bash
# File: ui/src/pages/admin/CollectionCenterManagementPage.jsx
# File: ui/src/pages/admin/CollectionCenterManagementPage.css
```

**2. Center Form Component**
```bash
# File: ui/src/components/admin/CenterForm.jsx
# File: ui/src/components/admin/CenterForm.css
```

**3. Bulk Import Component**
```bash
# File: ui/src/components/admin/BulkImport.jsx
# File: ui/src/components/admin/BulkImport.css
```

### What to Include:

**Page Features:**
- List all centers in a table
- Search bar (filter by name/address)
- Sort dropdown (name, date, distance)
- "Add New Center" button
- "Bulk Import CSV" button
- Edit/Delete buttons for each center

**Form Fields:**
- Name (text, required)
- Address (textarea, required)
- Contact Number (text, required, validation: +91XXXXXXXXXX)
- Latitude (number, required, range: 8-37)
- Longitude (number, required, range: 68-97)
- Operating Hours (text, required)

**Validation Function:**
```javascript
const validateCenter = (data) => {
  const errors = {};
  
  if (!data.name) errors.name = 'Name is required';
  if (!data.address) errors.address = 'Address is required';
  
  // Phone validation
  const phoneRegex = /^(\+91)?[6-9]\d{9}$/;
  if (!phoneRegex.test(data.contact_number)) {
    errors.contact_number = 'Invalid phone number';
  }
  
  // GPS validation (India bounds)
  if (data.latitude < 8 || data.latitude > 37) {
    errors.latitude = 'Latitude must be between 8 and 37';
  }
  if (data.longitude < 68 || data.longitude > 97) {
    errors.longitude = 'Longitude must be between 68 and 97';
  }
  
  return errors;
};
```

**CSV Format:**
```csv
name,address,contact_number,latitude,longitude,operating_hours
"Green Center","123 Main St, Delhi","+919876543210",28.6139,77.2090,"9 AM - 6 PM"
```

---

## STEP 3: Events Management

### Files to Create:

**1. Events Management Page**
```bash
# File: ui/src/pages/admin/EventManagementPage.jsx
# File: ui/src/pages/admin/EventManagementPage.css
```

**2. Event Form Component**
```bash
# File: ui/src/components/admin/EventForm.jsx
# File: ui/src/components/admin/EventForm.css
```

### What to Include:

**Page Features:**
- List all events (table format)
- Visual distinction for past events (gray out)
- "Add New Event" button
- Edit/Delete buttons for each event
- Date sorting (upcoming first)

**Form Fields:**
- Title (text, required)
- Description (textarea, required)
- Event Date (date picker, required)
- Contact Info (text, optional)

**Code Template:**
```jsx
import { useState, useEffect } from 'react';
import * as eventsAPI from '../../services/eventsAPI';

const EventManagementPage = () => {
  const [events, setEvents] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingEvent, setEditingEvent] = useState(null);

  const loadEvents = async () => {
    const response = await eventsAPI.getEvents();
    setEvents(response.events || []);
  };

  const handleDelete = async (eventId) => {
    if (confirm('Delete this event?')) {
      await eventsAPI.deleteEvent(eventId);
      loadEvents();
    }
  };

  // Add your UI here
};
```

---

## STEP 4: Gallery Management

### Files to Create:

**1. Gallery Management Page**
```bash
# File: ui/src/pages/admin/GalleryManagementPage.jsx
# File: ui/src/pages/admin/GalleryManagementPage.css
```

**2. Image Upload Form**
```bash
# File: ui/src/components/admin/ImageUploadForm.jsx
# File: ui/src/components/admin/ImageUploadForm.css
```

### What to Include:

**Page Features:**
- Grid of uploaded images with thumbnails
- "Upload New Image" button
- Edit caption button for each image
- Delete button for each image
- Display order input for each image

**Form Fields:**
- Image File (file input, required)
- Image Preview (show selected image)
- Caption (text, optional)
- Display Order (number, default: 0)

**File Validation:**
```javascript
const validateImage = (file) => {
  const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
  const maxSize = 5 * 1024 * 1024; // 5MB
  
  if (!validTypes.includes(file.type)) {
    return { valid: false, error: 'Only JPEG, PNG, WebP allowed' };
  }
  
  if (file.size > maxSize) {
    return { valid: false, error: 'File must be less than 5MB' };
  }
  
  return { valid: true };
};
```

---

## STEP 5: Create Common Components

### 1. Confirmation Dialog

**File:** `ui/src/components/admin/ConfirmDialog.jsx`

```jsx
const ConfirmDialog = ({ isOpen, message, onConfirm, onCancel }) => {
  if (!isOpen) return null;

  return (
    <div className="confirm-dialog-overlay" onClick={onCancel}>
      <div className="confirm-dialog" onClick={(e) => e.stopPropagation()}>
        <h3>Confirm Action</h3>
        <p>{message}</p>
        <div className="dialog-actions">
          <button onClick={onCancel} className="btn-cancel">Cancel</button>
          <button onClick={onConfirm} className="btn-confirm">Confirm</button>
        </div>
      </div>
    </div>
  );
};
```

### 2. Admin Validators

**File:** `ui/src/utils/adminValidators.js`

```javascript
export const validateGPSCoordinates = (lat, lon) => {
  if (lat < 8 || lat > 37 || lon < 68 || lon > 97) {
    return { valid: false, error: 'Coordinates outside India bounds' };
  }
  return { valid: true };
};

export const validatePhoneNumber = (phone) => {
  const regex = /^(\+91)?[6-9]\d{9}$/;
  if (!regex.test(phone)) {
    return { valid: false, error: 'Invalid Indian phone number' };
  }
  return { valid: true };
};

export const validateImageFile = (file) => {
  const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
  const maxSize = 5 * 1024 * 1024;
  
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

## STEP 6: Update App Routing

**File:** `ui/src/App.jsx`

Add these routes:

```jsx
import AdminDashboardPage from './pages/admin/AdminDashboardPage';
import EngagementMetricsPage from './pages/admin/EngagementMetricsPage';
import CollectionCenterManagementPage from './pages/admin/CollectionCenterManagementPage';
import EventManagementPage from './pages/admin/EventManagementPage';
import GalleryManagementPage from './pages/admin/GalleryManagementPage';

// In your Routes:
<Route path="/admin/dashboard" element={<AdminDashboardPage />} />
<Route path="/admin/engagement" element={<EngagementMetricsPage />} />
<Route path="/admin/collection-centers" element={<CollectionCenterManagementPage />} />
<Route path="/admin/events" element={<EventManagementPage />} />
<Route path="/admin/gallery" element={<GalleryManagementPage />} />
```

---

## STEP 7: Test Each Page

### Testing Checklist:

For each admin page, verify:

- [ ] Page loads without errors
- [ ] Data fetches from API correctly
- [ ] Create operation works
- [ ] Edit operation works
- [ ] Delete operation works (with confirmation)
- [ ] Form validation works
- [ ] Error messages display
- [ ] Success messages display
- [ ] Loading states show
- [ ] Responsive on mobile
- [ ] Admin authentication required

### Test Commands:

```bash
# Start the dev server
cd ui
npm run dev

# Open browser to:
http://localhost:5173/admin/dashboard
http://localhost:5173/admin/engagement
http://localhost:5173/admin/collection-centers
http://localhost:5173/admin/events
http://localhost:5173/admin/gallery
```

---

## Quick Reference: API Calls

```javascript
// Engagement Metrics
import * as statisticsAPI from '../../services/statisticsAPI';
await statisticsAPI.getEngagementMetrics(startDate, endDate);

// Collection Centers
import * as collectionCentersAPI from '../../services/collectionCentersAPI';
await collectionCentersAPI.getCenters();
await collectionCentersAPI.createCenter(data);
await collectionCentersAPI.updateCenter(id, data);
await collectionCentersAPI.deleteCenter(id);
await collectionCentersAPI.bulkImport(csvFile);

// Events
import * as eventsAPI from '../../services/eventsAPI';
await eventsAPI.getEvents();
await eventsAPI.createEvent(data);
await eventsAPI.updateEvent(id, data);
await eventsAPI.deleteEvent(id);

// Gallery
import * as galleryAPI from '../../services/galleryAPI';
await galleryAPI.getImages();
await galleryAPI.uploadImage(file, caption, order);
await galleryAPI.deleteImage(id);
```

---

## Summary

**Order of Implementation:**
1. ✅ Platform Statistics Dashboard (DONE)
2. ⏳ Engagement Metrics Page (Step 1)
3. ⏳ Collection Center Management (Step 2)
4. ⏳ Events Management (Step 3)
5. ⏳ Gallery Management (Step 4)
6. ⏳ Common Components (Step 5)
7. ⏳ Update Routing (Step 6)
8. ⏳ Test Everything (Step 7)

**Estimated Time:**
- Step 1: 1-2 hours
- Step 2: 2-3 hours
- Step 3: 1-2 hours
- Step 4: 1-2 hours
- Step 5: 30 minutes
- Step 6: 15 minutes
- Step 7: 1 hour

**Total: 7-11 hours**

Start with Step 1 (Engagement Metrics) and work through each step sequentially!
