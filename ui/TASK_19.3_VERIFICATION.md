# Task 19.3 Verification Guide

## Prerequisites
1. Ensure you're in the `ui/` directory
2. Install dependencies: `npm install`
3. Backend API should be running (for authentication)

## Verification Steps

### 1. Start Development Server
```bash
cd ui
npm install  # Install new prop-types dependency
npm run dev
```

### 2. Login and Access Dashboard
1. Navigate to `http://localhost:5173` (or the port shown)
2. Login with test credentials
3. You should be redirected to the dashboard

### 3. Verify Dashboard Components

#### Welcome Section
- [ ] User's name is displayed in the welcome message
- [ ] Role badges are visible showing all assigned roles
- [ ] Role badges have gradient styling

#### Quick Stats Section
- [ ] Four stat cards are displayed:
  - Recent Analyses
  - Pending Reports
  - Total Uploads
  - Success Rate
- [ ] Stat cards show icons, values, and trends
- [ ] Hover effects work on stat cards

#### Quick Actions Section
- [ ] Action buttons are displayed based on user role
- [ ] For Farmer role: Upload Image, View Results, Submit Feedback
- [ ] For Cooperative Admin: Activity Reports, Member Management, Statistics
- [ ] For Stakeholder: Environmental Reports, Aggregate Stats, Trends
- [ ] Clicking action buttons navigates to correct pages
- [ ] Hover effects work (arrow moves, border highlights)

#### Recent Activity Section
- [ ] Activity feed displays 3 recent activities
- [ ] Each activity shows icon, title, description, and timestamp
- [ ] Timestamps are formatted correctly (e.g., "15 min ago")
- [ ] Hover effects work on activity items

### 4. Verify Navigation

#### Desktop Navigation (>768px)
- [ ] Sidebar is fixed on the left
- [ ] Navigation items show icons and text
- [ ] Active route is highlighted with green background and left border
- [ ] Clicking navigation items changes the active state
- [ ] User profile shows username and roles at bottom
- [ ] Logout button is visible and functional

#### Breadcrumb Navigation
- [ ] Breadcrumb shows "Home" on dashboard
- [ ] Breadcrumb shows "Home / Analysis" on analysis page
- [ ] Breadcrumb shows "Home / Reports" on reports page
- [ ] Breadcrumb links are clickable

### 5. Verify Mobile Responsiveness

#### Mobile View (≤480px)
- [ ] Mobile header is visible at top
- [ ] Hamburger menu icon is visible
- [ ] Logo is centered in mobile header
- [ ] User avatar circle is visible on right
- [ ] Clicking hamburger opens sidebar from left
- [ ] Overlay appears behind sidebar
- [ ] Clicking overlay closes sidebar
- [ ] Clicking navigation item closes sidebar
- [ ] Main content is full width
- [ ] Stats are in single column
- [ ] Action buttons are in single column

#### Tablet View (481px-768px)
- [ ] Mobile header is visible
- [ ] Stats are in 2-column grid
- [ ] Action buttons are in 2-column grid
- [ ] Sidebar slides in from left

#### Desktop View (>768px)
- [ ] Mobile header is hidden
- [ ] Sidebar is fixed and always visible
- [ ] Stats are in 4-column grid
- [ ] Action buttons are in 3-column grid
- [ ] Main content has left margin for sidebar

### 6. Verify Role-Based Visibility

#### Test with Farmer Role
1. Login as farmer
2. Verify actions: Upload Image, View Results, Submit Feedback
3. Verify navigation: Dashboard, Analysis visible
4. Verify Reports is NOT visible (no permission)

#### Test with Cooperative Admin Role
1. Login as cooperative_admin
2. Verify actions: Activity Reports, Member Management, Statistics
3. Verify navigation: Dashboard, Reports visible
4. Verify Analysis is NOT visible (no upload_image permission)

#### Test with Stakeholder Role
1. Login as stakeholder
2. Verify actions: Environmental Reports, Aggregate Stats, Trends
3. Verify navigation: Dashboard, Reports visible
4. Verify Analysis is NOT visible (no upload_image permission)

### 7. Verify Accessibility

#### Keyboard Navigation
- [ ] Tab key navigates through all interactive elements
- [ ] Enter key activates buttons and links
- [ ] Escape key closes mobile menu
- [ ] Focus indicators are visible

#### Screen Reader
- [ ] Navigation has proper ARIA labels
- [ ] Hamburger menu has aria-expanded attribute
- [ ] Breadcrumb has aria-label="Breadcrumb"
- [ ] Current page in breadcrumb has aria-current="page"

### 8. Verify Styling

#### Colors and Themes
- [ ] Primary color (green) is used consistently
- [ ] Stat cards have color-coded left borders
- [ ] Role badges have gradient backgrounds
- [ ] Hover states change colors appropriately

#### Animations
- [ ] Hamburger menu animates smoothly
- [ ] Sidebar slides in/out smoothly
- [ ] Stat cards lift on hover
- [ ] Action button arrows move on hover
- [ ] All transitions are smooth (0.2-0.3s)

### 9. Browser Compatibility
Test in multiple browsers:
- [ ] Chrome/Edge (Chromium)
- [ ] Firefox
- [ ] Safari (if available)
- [ ] Mobile browsers (Chrome Mobile, Safari iOS)

### 10. Performance
- [ ] Page loads quickly (<2s)
- [ ] No console errors
- [ ] No console warnings
- [ ] Smooth animations (60fps)
- [ ] No layout shifts

## Common Issues and Solutions

### Issue: PropTypes errors
**Solution:** Run `npm install` to install prop-types dependency

### Issue: Mobile menu doesn't close
**Solution:** Check that closeMobileMenu is called on navigation clicks

### Issue: Active route not highlighting
**Solution:** Verify useLocation hook is working and pathname matches

### Issue: Role-based actions not showing
**Solution:** Check hasPermission function in authStore

### Issue: Styles not applying
**Solution:** Verify index.css is imported in main.jsx

### Issue: Responsive breakpoints not working
**Solution:** Test with browser DevTools responsive mode

## Expected Console Output
No errors or warnings should appear in the console.

## Success Criteria
- ✅ All dashboard sections render correctly
- ✅ Role-based UI elements show/hide appropriately
- ✅ Navigation works on desktop and mobile
- ✅ Responsive design works at all breakpoints
- ✅ No console errors or warnings
- ✅ Accessibility features work correctly
- ✅ All hover and animation effects work smoothly

## Next Steps After Verification
1. Connect to real API endpoints for stats and activities
2. Add loading states
3. Add error handling
4. Implement data refresh functionality
5. Add unit tests for components
6. Add E2E tests for user flows
