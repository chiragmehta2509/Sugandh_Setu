# Admin Dashboard Access Guide

## Quick Start

### 1. Start the Application

**Backend (Terminal 1):**
```bash
python app.py
```
Backend runs on: `http://localhost:5000`

**Frontend (Terminal 2):**
```bash
cd ui
npm start
```
Frontend runs on: `http://localhost:3000`

### 2. Create Admin User (if not exists)

Run the test user creation script:
```bash
python create_test_users.py
```

This creates test users including admin accounts.

### 3. Login as Admin

1. Navigate to: `http://localhost:3000/login`
2. Use admin credentials from `create_test_users.py`
3. After login, you'll see an "Admin" link in the sidebar (⚙️ icon)

## Admin Dashboard URLs

Once logged in as admin, access these pages:

| Page | URL | Description |
|------|-----|-------------|
| **Main Dashboard** | `http://localhost:3000/admin` | Platform statistics, recent submissions |
| **Engagement Metrics** | `http://localhost:3000/admin/engagement` | DAU charts, retention, user tiers |
| **Collection Centers** | `http://localhost:3000/admin/centers` | Manage centers, bulk import |
| **Event Management** | `http://localhost:3000/admin/events` | Create/edit/delete events |
| **Gallery Management** | `http://localhost:3000/admin/gallery` | Upload/manage images |

## Navigation

### From Sidebar
- Click the **"Admin"** link (⚙️ icon) in the left sidebar
- Only visible to users with `manage_users` permission

### From Admin Dashboard
The main admin dashboard (`/admin`) has navigation cards to:
- Engagement Metrics
- Collection Centers
- Events
- Gallery

### Direct URL Access
You can bookmark or directly navigate to any admin URL listed above.

## User Permissions

Admin pages require specific permissions:

| Permission | Access |
|------------|--------|
| `manage_users` | Admin dashboard access |
| `manage_collection_centers` | Collection center CRUD |
| `manage_events` | Event CRUD |
| `manage_gallery` | Gallery upload/delete |
| `view_platform_statistics` | Platform metrics |

Check `core_module/auth/permissions.py` for full permission list.

## Testing Admin Features

### Platform Statistics
1. Go to `/admin`
2. Verify metrics display (users, waste, points, centers, DAU)
3. Check recent submissions table
4. Wait 60 seconds to test auto-refresh

### Engagement Metrics
1. Go to `/admin/engagement`
2. Change date range (7/30/90 days)
3. Verify charts render (DAU line chart, tier bar chart)
4. Check metric cards update

### Collection Centers
1. Go to `/admin/centers`
2. Test search and sort
3. Click "Add Center" - test form validation
4. Edit existing center
5. Test "Bulk Import" with CSV file
6. Delete a center (with confirmation)

### Event Management
1. Go to `/admin/events`
2. Filter by upcoming/past
3. Create new event with image URL
4. Edit event details
5. Delete event (with confirmation)

### Gallery Management
1. Go to `/admin/gallery`
2. Filter by category
3. Upload image (test 5MB limit, file type validation)
4. View image preview
5. Delete image (with confirmation)

## Troubleshooting

### "Admin link not showing"
- Ensure you're logged in as admin user
- Check user has `manage_users` permission
- Verify `hasPermission('manage_users')` in browser console

### "404 Not Found on admin pages"
- Ensure React dev server is running (`npm start` in ui folder)
- Check browser console for routing errors
- Verify `App.jsx` has admin routes

### "API errors on admin pages"
- Ensure Flask backend is running (`python app.py`)
- Check backend logs for errors
- Verify admin API endpoints in `core_module/api/blueprints/admin.py`

### "Permission denied"
- Check user role and permissions in database
- Admin users need appropriate permissions
- Use `create_test_users.py` to create proper admin accounts

## Development Tips

### Hot Reload
- Frontend: Changes auto-reload (React dev server)
- Backend: Restart Flask server after Python changes

### Browser DevTools
- Open DevTools (F12)
- Check Console for errors
- Network tab shows API calls
- React DevTools for component inspection

### API Testing
Test admin endpoints directly:
```bash
# Get platform statistics
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:5000/api/admin/statistics

# Get engagement metrics
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:5000/api/admin/engagement-metrics?days=30
```

## Production Deployment

### Build Frontend
```bash
cd ui
npm run build
```

### Environment Variables
Set in `.env`:
```
FLASK_ENV=production
SECRET_KEY=your-secret-key
DATABASE_URL=your-database-url
```

### Serve Static Files
Configure Flask to serve React build:
```python
# In app.py
app = Flask(__name__, static_folder='ui/build', static_url_path='')

@app.route('/')
def serve():
    return send_from_directory(app.static_folder, 'index.html')
```

## Security Notes

1. **Admin Access**: Only grant admin permissions to trusted users
2. **HTTPS**: Use HTTPS in production
3. **CORS**: Configure proper CORS settings
4. **Rate Limiting**: Admin endpoints have rate limiting enabled
5. **Input Validation**: All forms have client and server-side validation
6. **File Upload**: Image uploads limited to 5MB, specific file types only

## Support

For issues or questions:
1. Check browser console for errors
2. Check Flask logs for backend errors
3. Review `ADMIN_DASHBOARD_COMPLETE.md` for implementation details
4. Review `ADMIN_UI_IMPLEMENTATION_GUIDE.md` for component documentation
