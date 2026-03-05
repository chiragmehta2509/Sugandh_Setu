# Implementation Plan: Enhanced User Features & Rewards System

## Overview

This implementation plan breaks down the Enhanced User Features & Rewards System into discrete coding tasks. The system extends SugandhSetu with gamification (points and rewards), improved navigation, collection center discovery, enhanced waste classification, and administrative capabilities. Implementation follows a user-facing-first approach to deliver value early, then builds out admin features.

**Technology Stack:**
- Backend: Python 3.9+, Flask 2.x, PostgreSQL 14+, Redis
- Frontend: React 18, Vite, React Router v6, Zustand, Chart.js
- PDF Generation: ReportLab or WeasyPrint
- Image Processing: Pillow

**Implementation Strategy:**
1. Database schema and core backend components first
2. User-facing features (navigation, points display, notifications)
3. Collection centers and waste classification
4. Enhanced reporting with image embedding
5. Admin dashboard and management features
6. Testing and optimization

## Tasks

- [x] 1. Database schema setup and migrations
  - Create all new database tables (points_transactions, milestones, user_milestones, notifications, events, gallery_images, collection_centers, certificates, product_recommendations)
  - Create database indexes for performance optimization
  - Create materialized view for user_points_balance
  - Create database functions (get_user_points_balance, calculate_distance_km, get_nearby_centers)
  - Insert default milestone data (500 points certificate, 1000 points gift hamper)
  - Insert default product recommendations for citrus and non-citrus waste
  - Create database migration script with rollback capability
  - _Requirements: 7, 8, 9, 12, 13, 14, 15, 23_

- [ ] 2. Implement Points Engine component
  - [x] 2.1 Create PointsEngine class with database manager dependency injection
    - Implement calculate_points method (20 points per kg, 2 decimal precision)
    - Implement award_points method with atomic transaction support
    - Implement get_user_balance method with caching
    - Implement get_points_history method with pagination
    - Implement check_milestone method for 500 and 1000 point thresholds
    - Implement get_milestone_progress method
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.6, 10, 11_
  
  - [ ]* 2.2 Write unit tests for Points Engine
    - Test points calculation accuracy (20 points per kg)
    - Test decimal rounding to 2 places
    - Test atomic transaction rollback on failure
    - Test duplicate submission prevention
    - Test milestone detection at 500 and 1000 points
    - Test negative points prevention
    - _Requirements: 7, 23.3_
  
  - [ ]* 2.3 Write property test for Points Engine
    - **Property 1: Points calculation is deterministic**
    - **Validates: Requirements 7.1, 7.2**
    - For any weight W, calculate_points(W) always returns same value
  
  - [ ]* 2.4 Write property test for transaction atomicity
    - **Property 2: Points balance equals sum of transactions**
    - **Validates: Requirements 23.5**
    - For any user, balance = sum of all transaction points

- [ ] 3. Implement Notification Service component
  - [x] 3.1 Create NotificationService class with database and email service dependencies
    - Implement create_notification method with delivery logic
    - Implement get_user_notifications method with pagination (20 per page)
    - Implement mark_as_read method
    - Implement get_unread_count method
    - Add retry logic with exponential backoff (3 attempts)
    - _Requirements: 3, 9, 28_
  
  - [ ]* 3.2 Write unit tests for Notification Service
    - Test notification creation and delivery
    - Test pagination with 20 items per page
    - Test mark as read functionality
    - Test unread count calculation
    - Test retry logic with exponential backoff
    - _Requirements: 3, 28.4_

- [ ] 4. Implement Certificate Generator component
  - [x] 4.1 Create CertificateGenerator class with storage and template dependencies
    - Implement generate_certificate method using ReportLab or WeasyPrint
    - Create certificate PDF template with SugandhSetu branding
    - Include user name, achievement date, points milestone, unique certificate ID
    - Implement get_certificate method for retrieval
    - Store certificates in designated storage location
    - _Requirements: 8.2, 8.3, 8.5, 8.6_
  
  - [ ]* 4.2 Write unit tests for Certificate Generator
    - Test PDF generation completes within 5 seconds
    - Test certificate includes all required fields
    - Test unique certificate ID generation
    - Test certificate storage and retrieval
    - _Requirements: 8.3, 8.5_

- [ ] 5. Checkpoint - Core backend components complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 6. Implement Collection Center Manager component
  - [x] 6.1 Create CollectionCenterManager class with database and cache dependencies
    - Implement create_center method with GPS validation (India bounds: lat 8-37, lon 68-97)
    - Implement update_center method
    - Implement delete_center method with reference checking
    - Implement get_nearby_centers using Haversine formula (Earth radius 6371 km)
    - Implement get_all_centers with alphabetical sorting
    - Implement calculate_distance method using Haversine formula
    - Add Redis caching with 5-minute TTL
    - _Requirements: 12, 13.1, 13.2, 13.3, 13.4, 13.7, 22.5_
  
  - [ ]* 6.2 Write unit tests for Collection Center Manager
    - Test GPS coordinate validation within India bounds
    - Test Haversine distance calculation accuracy
    - Test proximity sorting by distance
    - Test alphabetical fallback when GPS unavailable
    - Test deletion prevention for referenced centers
    - Test cache TTL of 5 minutes
    - _Requirements: 12.7, 13.7, 22.5_
  
  - [ ]* 6.3 Write property test for distance calculation
    - **Property 3: Distance is symmetric**
    - **Validates: Requirements 13.7**
    - For any two points A and B, distance(A, B) = distance(B, A)

- [ ] 7. Implement Waste Classifier component
  - [x] 7.1 Create WasteClassifier class with ML model service dependency
    - Implement classify_waste method returning waste type and confidence
    - Implement needs_manual_review method (threshold: 70% confidence)
    - Integrate with existing image analysis pipeline
    - Return results within 3 seconds
    - _Requirements: 14.1, 14.2, 14.3, 14.4_
  
  - [ ]* 7.2 Write unit tests for Waste Classifier
    - Test classification returns citrus or non-citrus
    - Test confidence score range (0-100%)
    - Test manual review flag for confidence < 70%
    - Test classification completes within 3 seconds
    - _Requirements: 14.2, 14.4_

- [ ] 8. Implement Product Recommender component
  - [x] 8.1 Create ProductRecommender class
    - Implement get_recommendations method
    - Return oil extraction, candle making, aroma perfume for citrus fruit
    - Return composting, bio-fertilizer for non-citrus fruit
    - Include product descriptions and economic values from database
    - _Requirements: 15.1, 15.2, 15.4, 15.5_
  
  - [ ]* 8.2 Write unit tests for Product Recommender
    - Test citrus recommendations include oil extraction, candles, perfume
    - Test non-citrus recommendations include compost, bio-fertilizer
    - Test recommendations include descriptions and economic values
    - _Requirements: 15.1, 15.2, 15.4, 15.5_

- [ ] 9. Implement Enhanced Report Generator component
  - [x] 9.1 Create EnhancedReportGenerator class extending existing report generator
    - Implement generate_submission_report method
    - Embed waste image in PDF with Pillow optimization (resize if > 1MB)
    - Include user details (name, contact, location)
    - Include waste classification and confidence score
    - Include all product recommendations
    - Include points earned and total balance
    - Include submission timestamp and unique ID
    - Include SugandhSetu logo and branding
    - Format for A4 paper size
    - Generate within 5 seconds
    - _Requirements: 16, 17_
  
  - [ ]* 9.2 Write unit tests for Enhanced Report Generator
    - Test image embedding and optimization
    - Test all required fields present in PDF
    - Test generation completes within 5 seconds
    - Test A4 paper size formatting
    - Test image placeholder when image fails to load
    - _Requirements: 16.8, 17.2, 17.4_

- [ ] 10. Checkpoint - Backend components complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 11. Implement Statistics Aggregator component
  - [x] 11.1 Create StatisticsAggregator class with database and cache dependencies
    - Implement get_user_statistics method (total waste, points, submissions, timeline)
    - Implement get_platform_statistics method for admin dashboard
    - Implement get_engagement_metrics method (DAU, retention, submission frequency)
    - Implement get_submission_timeline method for 12-month chart data
    - Add Redis caching (user stats: 5 min TTL, platform stats: 1 min TTL)
    - _Requirements: 6, 19, 20_
  
  - [ ]* 11.2 Write unit tests for Statistics Aggregator
    - Test user statistics calculation accuracy
    - Test platform statistics aggregation
    - Test engagement metrics calculations
    - Test 12-month timeline data generation
    - Test cache TTL (user: 5 min, platform: 1 min)
    - _Requirements: 6.6, 19.8, 22.5_

- [ ] 12. Implement backend API endpoints - Points and Rewards
  - [x] 12.1 Create Flask routes for points endpoints
    - GET /api/v1/points/balance (with authentication)
    - GET /api/v1/points/history (with pagination, date filtering)
    - GET /api/v1/points/milestone-progress (with authentication)
    - POST /api/v1/certificates/download/{certificate_id} (with authentication)
    - Add rate limiting (100 requests per hour)
    - Add response caching where appropriate
    - _Requirements: 7, 8, 10, 11_
  
  - [ ]* 12.2 Write integration tests for points API endpoints
    - Test authentication requirement
    - Test pagination for points history
    - Test date range filtering
    - Test certificate download
    - Test rate limiting enforcement
    - _Requirements: 11.4, 11.5_

- [ ] 13. Implement backend API endpoints - Notifications
  - [x] 13.1 Create Flask routes for notification endpoints
    - GET /api/v1/notifications (with pagination, unread filter)
    - PUT /api/v1/notifications/{notification_id}/read
    - Add rate limiting (100 requests per hour)
    - Return unread count in response
    - _Requirements: 3, 28_
  
  - [ ]* 13.2 Write integration tests for notification API endpoints
    - Test pagination with 20 items per page
    - Test unread filter functionality
    - Test mark as read updates
    - Test unread count accuracy
    - _Requirements: 3.5, 28.2_

- [ ] 14. Implement backend API endpoints - Collection Centers
  - [x] 14.1 Create Flask routes for collection center endpoints
    - GET /api/v1/collection-centers (with GPS proximity sorting)
    - POST /api/v1/admin/collection-centers (admin only)
    - PUT /api/v1/admin/collection-centers/{center_id} (admin only)
    - DELETE /api/v1/admin/collection-centers/{center_id} (admin only)
    - POST /api/v1/admin/collection-centers/bulk-import (admin only, CSV upload)
    - Add rate limiting (100 requests per hour for users, 1000 for admin)
    - _Requirements: 12, 13, 21_
  
  - [ ]* 14.2 Write integration tests for collection center API endpoints
    - Test proximity sorting with GPS coordinates
    - Test alphabetical fallback without GPS
    - Test admin authentication requirement
    - Test bulk CSV import with validation
    - Test deletion prevention for referenced centers
    - _Requirements: 12.7, 13.4, 21.6_

- [ ] 15. Implement backend API endpoints - Submissions and Classification
  - [x] 15.1 Enhance existing submission endpoint with new features
    - POST /api/v1/submissions (add classification, points, recommendations)
    - GET /api/v1/submissions/{submission_id} (add classification details)
    - Integrate WasteClassifier for automatic classification
    - Integrate PointsEngine for automatic points award
    - Integrate ProductRecommender for recommendations
    - Trigger NotificationService for milestone achievements
    - Complete processing within 10 seconds
    - Add rate limiting (10 submissions per hour)
    - _Requirements: 7, 14, 15, 22.2_
  
  - [ ]* 15.2 Write integration tests for enhanced submission endpoint
    - Test end-to-end submission with classification
    - Test points awarded correctly (20 per kg)
    - Test product recommendations returned
    - Test milestone notification triggered at 500 and 1000 points
    - Test processing completes within 10 seconds
    - Test rate limiting enforcement
    - _Requirements: 7.6, 14.2, 22.2_

- [ ] 16. Checkpoint - Backend API endpoints complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 17. Implement backend API endpoints - Reports
  - [x] 17.1 Create Flask routes for enhanced report generation
    - GET /api/v1/reports/submission/{submission_id} (generate PDF with image)
    - Add include_image query parameter (default: true)
    - Return PDF with proper Content-Type and Content-Disposition headers
    - Add rate limiting (20 reports per hour)
    - _Requirements: 16, 17_
  
  - [ ]* 17.2 Write integration tests for report API endpoints
    - Test PDF generation with embedded image
    - Test PDF generation without image
    - Test all required fields present in PDF
    - Test generation completes within 5 seconds
    - Test rate limiting enforcement
    - _Requirements: 16.8, 17.1_

- [ ] 18. Implement backend API endpoints - Statistics
  - [x] 18.1 Create Flask routes for statistics endpoints
    - GET /api/v1/statistics/user (with authentication)
    - Return cached results with 5-minute TTL
    - Response time < 200ms
    - _Requirements: 6_
  
  - [ ]* 18.2 Write integration tests for statistics API endpoints
    - Test user statistics calculation
    - Test 12-month timeline data
    - Test response time < 200ms
    - Test cache effectiveness
    - _Requirements: 6.4, 6.6_

- [ ] 19. Implement backend API endpoints - Events and Gallery
  - [x] 19.1 Create Flask routes for events and gallery
    - GET /api/v1/events (with month/year filtering)
    - GET /api/v1/gallery (with pagination)
    - GET /api/v1/gallery/thumbnails/{image_id}
    - GET /api/v1/gallery/images/{image_id}
    - POST /api/v1/admin/events (admin only)
    - PUT /api/v1/admin/events/{event_id} (admin only)
    - DELETE /api/v1/admin/events/{event_id} (admin only)
    - POST /api/v1/admin/gallery (admin only, image upload)
    - DELETE /api/v1/admin/gallery/{image_id} (admin only)
    - _Requirements: 4, 5_
  
  - [ ]* 19.2 Write integration tests for events and gallery API endpoints
    - Test event filtering by month and year
    - Test gallery pagination
    - Test lazy loading for gallery images
    - Test admin authentication for management endpoints
    - _Requirements: 4.2, 5.5_

- [ ] 20. Implement backend API endpoints - Admin Dashboard
  - [x] 20.1 Create Flask routes for admin dashboard
    - GET /api/v1/admin/statistics (admin only, platform-wide stats)
    - GET /api/v1/admin/engagement (admin only, user engagement metrics)
    - Add admin authentication decorator with 30-minute session timeout
    - Add audit logging for all admin actions
    - Response time < 500ms for statistics
    - _Requirements: 18, 19, 20, 27.5_
  
  - [ ]* 20.2 Write integration tests for admin dashboard API endpoints
    - Test admin authentication requirement
    - Test 30-minute session timeout
    - Test platform statistics calculation
    - Test engagement metrics calculation
    - Test response time < 500ms
    - Test audit logging
    - _Requirements: 18.6, 19.7, 19.8, 27.5_

- [ ] 21. Implement security and validation middleware
  - [x] 21.1 Create admin authentication decorator
    - Validate admin role from existing RBAC system
    - Enforce 30-minute session timeout for admin operations
    - Log unauthorized access attempts
    - _Requirements: 18, 27.5_
  
  - [x] 21.2 Extend input validation framework
    - Add validation rules for collection center data (GPS bounds, contact format)
    - Add validation rules for points data (weight range 0.01-1000 kg)
    - Add validation rules for notification data
    - Add validation rules for event data
    - _Requirements: 12, 27.3_
  
  - [x] 21.3 Implement rate limiting configuration
    - Configure rate limits for all new endpoints
    - Add rate limit headers to responses
    - _Requirements: 22_
  
  - [ ]* 21.4 Write unit tests for security middleware
    - Test admin authentication enforcement
    - Test session timeout at 30 minutes
    - Test input validation for all new data types
    - Test rate limiting enforcement
    - _Requirements: 18.6, 27.3, 27.5_

- [ ] 22. Checkpoint - Backend implementation complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 23. Setup frontend project structure and dependencies
  - [x] 23.1 Install required npm packages
    - Install React Router v6 for navigation
    - Install Zustand for state management
    - Install Chart.js and react-chartjs-2 for statistics visualization
    - Install date-fns for date formatting
    - Install axios for API calls
    - _Requirements: 1, 6, 19, 20_
  
  - [x] 23.2 Create frontend directory structure
    - Create components directory with subdirectories (layout, dashboard, notifications, etc.)
    - Create hooks directory for custom hooks
    - Create services directory for API service modules
    - Create stores directory for Zustand stores
    - Create styles directory for CSS modules
    - Create utils directory for helper functions
    - _Requirements: All frontend requirements_

- [x] 24. Implement frontend state management stores
  - [x] 24.1 Create Zustand stores for state management
    - Create pointsStore (balance, milestone progress, transactions)
    - Create notificationStore (notifications, unread count)
    - Create statisticsStore (user statistics, timeline data)
    - Create collectionCenterStore (centers list, user location)
    - Create adminStore (platform statistics, engagement metrics)
    - _Requirements: 3, 6, 7, 10, 11, 13, 19, 20_
  
  - [ ]* 24.2 Write unit tests for Zustand stores
    - Test state updates for each store
    - Test async actions and error handling
    - Test cache invalidation logic
    - _Requirements: 26_

- [x] 25. Implement API service modules
  - [x] 25.1 Create API service modules for backend communication
    - Create pointsAPI service (getBalance, getHistory, getMilestoneProgress)
    - Create notificationsAPI service (getNotifications, markAsRead)
    - Create collectionCentersAPI service (getCenters, createCenter, updateCenter, deleteCenter)
    - Create submissionsAPI service (createSubmission, getSubmission)
    - Create reportsAPI service (generateReport, downloadCertificate)
    - Create statisticsAPI service (getUserStatistics, getPlatformStatistics, getEngagementMetrics)
    - Create eventsAPI service (getEvents, createEvent, updateEvent, deleteEvent)
    - Create galleryAPI service (getImages, uploadImage, deleteImage)
    - Add error handling and retry logic
    - Add request/response interceptors for authentication
    - _Requirements: All API-related requirements_
  
  - [ ]* 25.2 Write unit tests for API service modules
    - Test API call construction
    - Test error handling and retry logic
    - Test authentication header injection
    - _Requirements: 26.1_

- [ ] 26. Implement Navigation Menu component
  - [ ] 26.1 Create NavigationMenu component
    - Display links to About Us, Notifications, Events, Gallery, Statistics
    - Show unread notification badge
    - Highlight active page
    - Implement mobile-responsive design with touch-friendly targets (44x44px minimum)
    - Navigate within 500ms on menu item click
    - _Requirements: 1_
  
  - [ ]* 26.2 Write component tests for NavigationMenu
    - Test all menu items render correctly
    - Test active page highlighting
    - Test unread notification badge display
    - Test mobile responsiveness
    - Test touch target sizes (44x44px minimum)
    - _Requirements: 1.3, 1.4_

- [ ] 27. Implement Layout component with Header and Footer
  - [ ] 27.1 Create Layout component
    - Include Header with NavigationMenu and UserMenu
    - Include Footer with platform information
    - Maintain consistent positioning across all pages
    - Implement responsive design for mobile devices
    - _Requirements: 1.5, 24_
  
  - [ ]* 27.2 Write component tests for Layout
    - Test header and footer render on all pages
    - Test responsive layout on different screen sizes
    - _Requirements: 1.5, 24_

- [ ] 28. Checkpoint - Frontend foundation complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 29. Implement Points Counter and Milestone Progress components
  - [x] 29.1 Create PointsCounter component
    - Display current points balance prominently
    - Display milestone progress with visual progress bar
    - Display points needed to reach next milestone
    - Display achieved milestone badges (certificate 🏆, gift hamper 🎁)
    - Update balance within 2 seconds when points awarded
    - _Requirements: 10_
  
  - [x] 29.2 Create MilestoneProgress component
    - Display circular progress indicator with percentage
    - Display next milestone threshold
    - Display points needed to reach next milestone
    - _Requirements: 10.2, 10.3_
  
  - [ ]* 29.3 Write component tests for Points Counter
    - Test points balance display
    - Test milestone progress bar rendering
    - Test achieved milestone badges display
    - Test real-time balance updates
    - _Requirements: 10.1, 10.4, 10.5_

- [x] 30. Implement Dashboard page with user statistics
  - [x] 30.1 Create Dashboard page component
    - Include PointsCounter component
    - Include MilestoneProgress component
    - Display recent submissions list
    - Display quick action buttons (New Submission, View History)
    - Load within 2 seconds
    - _Requirements: 6, 10_
  
  - [ ]* 30.2 Write component tests for Dashboard
    - Test all dashboard sections render
    - Test data loading and display
    - Test quick action buttons
    - _Requirements: 6, 10_

- [x] 31. Implement Notifications page
  - [x] 31.1 Create NotificationList component
    - Display notifications in reverse chronological order
    - Show notification icon based on type
    - Show notification message and timestamp
    - Show unread indicator for unread notifications
    - Mark notification as read on click
    - Navigate to relevant page based on notification type
    - Support pagination (20 per page)
    - _Requirements: 3_
  
  - [x] 31.2 Create NotificationFilters component
    - Add filter for unread notifications only
    - Add date range filter
    - _Requirements: 3.5_
  
  - [ ]* 31.3 Write component tests for Notifications page
    - Test notification list rendering
    - Test reverse chronological order
    - Test mark as read functionality
    - Test pagination with 20 items per page
    - Test unread filter
    - _Requirements: 3.1, 3.3, 3.5_

- [x] 32. Implement About Us page
  - [x] 32.1 Create AboutPage component
    - Display mission, vision, and objectives sections
    - Display contact information
    - Display partner organizations section
    - Load within 2 seconds on 3G connection
    - Implement responsive design for mobile
    - _Requirements: 2_
  
  - [ ]* 32.2 Write component tests for About Us page
    - Test all sections render correctly
    - Test responsive layout
    - _Requirements: 2.4, 24_

- [x] 33. Implement Events Calendar page
  - [x] 33.1 Create EventsCalendar component
    - Display events in chronological order
    - Show event date, title, and description
    - Highlight today's date
    - Display contact details for events with registration
    - Distinguish past events from upcoming events visually
    - _Requirements: 4_
  
  - [x] 33.2 Create MonthYearFilter component
    - Add month dropdown (1-12)
    - Add year input
    - Filter events by selected month and year
    - _Requirements: 4.2_
  
  - [ ]* 33.3 Write component tests for Events Calendar
    - Test event list rendering
    - Test chronological order
    - Test today's date highlighting
    - Test past/upcoming event distinction
    - Test month/year filtering
    - _Requirements: 4.1, 4.2, 4.3, 4.5_

- [x] 34. Checkpoint - User-facing pages (part 1) complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 35. Implement Photo Gallery page
  - [x] 35.1 Create ImageGrid component
    - Display images in responsive grid layout
    - Show thumbnails with lazy loading
    - Single-column grid on mobile devices
    - Support at least 100 images without performance degradation
    - _Requirements: 5.1, 5.5, 5.6, 24.4_
  
  - [x] 35.2 Create ImageModal component
    - Display full-size image in modal overlay
    - Add previous and next navigation controls
    - Display image caption
    - Close modal on outside click or ESC key
    - _Requirements: 5.2, 5.3, 5.4_
  
  - [x] 35.3 Create ImageThumbnail component
    - Optimize thumbnail loading with progressive loading
    - Add click handler to open modal
    - _Requirements: 5.5_
  
  - [ ]* 35.4 Write component tests for Photo Gallery
    - Test grid layout rendering
    - Test lazy loading functionality
    - Test modal open/close
    - Test image navigation in modal
    - Test mobile single-column layout
    - Test performance with 100+ images
    - _Requirements: 5.1, 5.2, 5.5, 5.6, 24.4_

- [x] 36. Implement Statistics page
  - [x] 36.1 Create StatsSummary component
    - Display total waste submitted (kg)
    - Display total points earned
    - Display number of submissions
    - Display current milestone progress
    - _Requirements: 6.1, 6.2, 6.3, 6.5_
  
  - [x] 36.2 Create SubmissionTimeline component using Chart.js
    - Display line chart of submissions over past 12 months
    - Show submission count and total weight as separate lines
    - Format dates as YYYY-MM
    - Make chart responsive
    - _Requirements: 6.4_
  
  - [x] 36.3 Create PointsHistory component
    - Display points transaction history in table format
    - Show transaction date, points awarded, submission reference, balance after
    - Support pagination (50 per page)
    - Support date range filtering
    - _Requirements: 11_
  
  - [ ]* 36.4 Write component tests for Statistics page
    - Test statistics summary display
    - Test timeline chart rendering with 12 months data
    - Test points history table
    - Test pagination and filtering
    - _Requirements: 6, 11_

- [x] 37. Implement Collection Centers page
  - [x] 37.1 Create useGeolocation custom hook
    - Request user's GPS location
    - Handle permission denial gracefully
    - Return location coordinates or error
    - _Requirements: 13.4, 26.4_
  
  - [x] 37.2 Create CollectionCentersList component
    - Display centers sorted by distance from user location
    - Show center name, address, contact number, operating hours
    - Show distance in kilometers (1 decimal place)
    - Show info banner when GPS unavailable (alphabetical order)
    - Add "Get Directions" button opening maps with coordinates
    - _Requirements: 13_
  
  - [x] 37.3 Create CenterCard component
    - Display center details in card format
    - Show distance badge when available
    - Add click handler for directions
    - _Requirements: 13.2, 13.3, 13.6_
  
  - [ ]* 37.4 Write component tests for Collection Centers page
    - Test proximity sorting with GPS
    - Test alphabetical sorting without GPS
    - Test distance display format
    - Test "Get Directions" functionality
    - Test info banner display
    - _Requirements: 13.1, 13.4, 13.6_

- [ ] 38. Implement enhanced Submission page
  - [ ] 38.1 Enhance existing SubmissionPage component
    - Keep existing ImageUpload, WeightInput, GPSCapture components
    - Update submission handler to receive classification and points
    - Navigate to SubmissionResultPage on success
    - Show loading state during processing (up to 10 seconds)
    - _Requirements: 14, 15, 22.2_
  
  - [ ] 38.2 Create SubmissionResultPage component
    - Display classification result (citrus/non-citrus) with confidence score
    - Display product recommendations with descriptions and economic values
    - Display points awarded and new balance
    - Add "Download Report" button
    - Show manual review notice if confidence < 70%
    - _Requirements: 14, 15, 16_
  
  - [ ]* 38.3 Write component tests for enhanced Submission page
    - Test submission flow end-to-end
    - Test classification result display
    - Test product recommendations display
    - Test points awarded display
    - Test manual review notice for low confidence
    - Test loading state during processing
    - _Requirements: 14.4, 15.3, 22.2_

- [x] 39. Checkpoint - User-facing pages (part 2) complete
  - Ensure all tests pass, ask the user if questions arise.

- [-] 40. Implement Admin Dashboard - Platform Statistics
  - [-] 40.1 Create AdminDashboard page component
    - Require admin authentication
    - Display platform statistics section
    - Display user engagement metrics section
    - Auto-refresh statistics every 60 seconds
    - _Requirements: 19, 20_
  
  - [x] 40.2 Create PlatformStatistics component
    - Display total users count
    - Display total waste collected (kg)
    - Display total points distributed
    - Display active collection centers count
    - Display daily active users count
    - Display 10 most recent submissions table
    - Update every 60 seconds without page reload
    - _Requirements: 19_
  
  - [ ]* 40.3 Write component tests for Platform Statistics
    - Test all statistics display correctly
    - Test recent submissions table
    - Test auto-refresh every 60 seconds
    - _Requirements: 19.7, 19.8_

- [ ] 41. Implement Admin Dashboard - Engagement Metrics
  - [ ] 41.1 Create EngagementMetrics component using Chart.js
    - Display daily active users line chart (past 30 days)
    - Display average submissions per user
    - Display user retention rate
    - Display average time between submissions
    - Display users by points tier bar chart (0-100, 101-500, 501-1000, 1001+)
    - Add date range filter
    - _Requirements: 20_
  
  - [ ]* 41.2 Write component tests for Engagement Metrics
    - Test DAU chart rendering with 30 days data
    - Test all metrics display
    - Test points tier distribution chart
    - Test date range filtering
    - _Requirements: 20.1, 20.5, 20.6_

- [ ] 42. Implement Admin Dashboard - Collection Center Management
  - [ ] 42.1 Create CollectionCenterManagement component
    - Display list of all collection centers
    - Add search functionality by name or address
    - Add sorting by name, creation date, or distance
    - Show full details on center selection
    - _Requirements: 21.1, 21.2, 21.3, 21.4_
  
  - [ ] 42.2 Create CenterForm component for create/edit
    - Add form fields for name, address, contact, GPS coordinates, operating hours
    - Validate GPS coordinates within India bounds (lat 8-37, lon 68-97)
    - Validate contact number format
    - Show success/error messages
    - _Requirements: 12_
  
  - [ ] 42.3 Create BulkImport component
    - Add CSV file upload input
    - Validate CSV format (columns: name, address, contact_number, latitude, longitude, operating_hours)
    - Display import results with success/error counts
    - Show detailed error messages for failed rows
    - _Requirements: 21.5, 21.6_
  
  - [ ]* 42.4 Write component tests for Collection Center Management
    - Test center list display
    - Test search functionality
    - Test sorting options
    - Test create/edit form validation
    - Test bulk CSV import with validation
    - _Requirements: 12, 21_

- [ ] 43. Implement Admin Dashboard - Events and Gallery Management
  - [ ] 43.1 Create EventManagement component
    - Display list of all events
    - Add create/edit/delete functionality
    - Validate event date format
    - Show past events with visual distinction
    - _Requirements: 4_
  
  - [ ] 43.2 Create GalleryManagement component
    - Display list of all gallery images
    - Add image upload functionality with preview
    - Add caption editing
    - Add display order management
    - Add delete functionality
    - Optimize uploaded images for web display
    - _Requirements: 5_
  
  - [ ]* 43.3 Write component tests for Events and Gallery Management
    - Test event CRUD operations
    - Test image upload and optimization
    - Test caption editing
    - Test display order management
    - _Requirements: 4, 5_

- [ ] 44. Checkpoint - Admin dashboard complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 45. Implement accessibility features
  - [x] 45.1 Add accessibility attributes to all components
    - Add alt text for all images (waste photos, gallery images, icons)
    - Add ARIA labels for dynamic content (notifications, statistics updates)
    - Add ARIA live regions for milestone achievement announcements
    - Ensure all interactive elements have accessible names
    - _Requirements: 25.1, 25.4, 25.5_
  
  - [x] 45.2 Implement keyboard navigation support
    - Ensure all interactive elements are keyboard accessible
    - Add visible focus indicators
    - Implement logical tab order
    - Add keyboard shortcuts for common actions
    - _Requirements: 25.2_
  
  - [x] 45.3 Ensure color contrast compliance
    - Verify all text has 4.5:1 contrast ratio minimum
    - Test with color contrast analyzer
    - Provide alternative visual indicators beyond color
    - _Requirements: 25.3_
  
  - [ ]* 45.4 Write accessibility tests
    - Test keyboard navigation for all pages
    - Test screen reader compatibility
    - Test color contrast ratios
    - Test ARIA labels and live regions
    - _Requirements: 25_

- [ ] 46. Implement mobile responsiveness
  - [ ] 46.1 Create responsive CSS for all components
    - Implement mobile-first responsive design
    - Use CSS media queries for breakpoints (< 768px mobile, >= 768px tablet/desktop)
    - Ensure touch targets are 44x44px minimum
    - Optimize images for mobile bandwidth
    - _Requirements: 24_
  
  - [ ] 46.2 Test mobile layouts
    - Test all pages on mobile viewport (< 768px)
    - Test gallery single-column layout on mobile
    - Test navigation menu on mobile
    - Test admin dashboard on tablet (>= 768px)
    - _Requirements: 24.1, 24.2, 24.4, 24.5_
  
  - [ ]* 46.3 Write responsive design tests
    - Test layout changes at breakpoints
    - Test touch target sizes
    - Test image optimization for mobile
    - _Requirements: 24_

- [ ] 47. Implement error handling and user feedback
  - [ ] 47.1 Create error handling components
    - Create ErrorBoundary component for React error catching
    - Create Toast notification component for user feedback
    - Create ErrorMessage component for form validation errors
    - _Requirements: 26_
  
  - [ ] 47.2 Add error handling to all API calls
    - Display user-friendly error messages for network errors
    - Add retry functionality for failed requests
    - Highlight invalid form fields with specific error messages
    - Show informative messages when GPS unavailable
    - Log all errors to centralized error tracking
    - _Requirements: 26_
  
  - [ ]* 47.3 Write error handling tests
    - Test error boundary catches and displays errors
    - Test network error handling and retry
    - Test form validation error display
    - Test GPS unavailable handling
    - _Requirements: 26_

- [ ] 48. Implement performance optimizations
  - [ ] 48.1 Add caching and optimization
    - Implement React.memo for expensive components
    - Add useMemo and useCallback for performance-critical operations
    - Implement virtual scrolling for long lists (gallery, points history)
    - Add image lazy loading for gallery
    - Implement code splitting for route-based chunks
    - _Requirements: 5.5, 22_
  
  - [ ] 48.2 Optimize API calls
    - Implement request debouncing for search inputs
    - Add request cancellation for abandoned requests
    - Implement optimistic UI updates for better perceived performance
    - _Requirements: 22_
  
  - [ ]* 48.3 Write performance tests
    - Test page load times (< 2 seconds on 3G)
    - Test gallery performance with 100+ images
    - Test concurrent user load (100 users)
    - Test concurrent submission processing (50 submissions)
    - _Requirements: 2.4, 5.6, 22.1, 22.2_

- [ ] 49. Checkpoint - Frontend implementation complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 50. Implement data security and privacy features
  - [ ] 50.1 Implement encryption for sensitive data
    - Use existing AES-256-GCM encryption for user contact information
    - Encrypt certificate PDFs with user information
    - Ensure all API calls use HTTPS
    - _Requirements: 27.1, 27.4_
  
  - [ ] 50.2 Implement admin session security
    - Enforce 30-minute session timeout for admin operations
    - Require re-authentication after timeout
    - Add audit logging for all admin actions (timestamp, user ID, action, IP address)
    - _Requirements: 18.6, 27.5_
  
  - [ ] 50.3 Implement input sanitization
    - Sanitize all user inputs to prevent SQL injection
    - Sanitize all user inputs to prevent XSS attacks
    - Validate file uploads (type, size, content)
    - _Requirements: 27.3_
  
  - [ ]* 50.4 Write security tests
    - Test encryption/decryption of sensitive data
    - Test admin session timeout enforcement
    - Test audit logging completeness
    - Test input sanitization for SQL injection attempts
    - Test input sanitization for XSS attempts
    - _Requirements: 27_

- [ ] 51. Implement system monitoring and health checks
  - [ ] 51.1 Create health check endpoint
    - GET /api/v1/health (public endpoint)
    - Verify database connectivity
    - Verify Redis cache connectivity
    - Return status within 1 second
    - _Requirements: 30_
  
  - [ ] 51.2 Add application logging
    - Log all API requests with timestamp, endpoint, user ID, response time
    - Log all errors with stack traces
    - Log all admin actions for audit trail
    - Configure log rotation and retention
    - _Requirements: 26.5, 27.5_
  
  - [ ]* 51.3 Write health check tests
    - Test health endpoint returns within 1 second
    - Test database connectivity check
    - Test Redis connectivity check
    - Test health endpoint returns proper status codes
    - _Requirements: 30_

- [ ] 52. Integration testing - End-to-end user flows
  - [ ]* 52.1 Write E2E test for submission and rewards flow
    - Test user submits waste with image and GPS
    - Test classification returns citrus or non-citrus
    - Test points awarded (20 per kg)
    - Test product recommendations displayed
    - Test milestone notification at 500 points
    - Test certificate generation at 500 points
    - Test gift hamper notification at 1000 points
    - _Requirements: 7, 8, 9, 14, 15_
  
  - [ ]* 52.2 Write E2E test for collection center discovery
    - Test user views collection centers with GPS
    - Test centers sorted by distance
    - Test distance calculation accuracy
    - Test fallback to alphabetical without GPS
    - _Requirements: 13_
  
  - [ ]* 52.3 Write E2E test for admin dashboard
    - Test admin login with valid credentials
    - Test platform statistics display
    - Test engagement metrics display
    - Test collection center management (create, edit, delete)
    - Test bulk CSV import
    - Test session timeout after 30 minutes
    - _Requirements: 18, 19, 20, 21_
  
  - [ ]* 52.4 Write E2E test for notification flow
    - Test notification created on milestone achievement
    - Test notification appears in Notification Center
    - Test unread badge display
    - Test mark as read functionality
    - Test email notification sent (if enabled)
    - _Requirements: 3, 28_

- [ ] 53. Performance testing and optimization
  - [ ]* 53.1 Run load tests
    - Test 100 concurrent users accessing platform
    - Test 50 concurrent submissions processing
    - Test 1000 points calculations per minute
    - Verify response times meet requirements
    - Identify and fix bottlenecks
    - _Requirements: 22_
  
  - [ ]* 53.2 Run database performance tests
    - Test query performance with 10,000 user records
    - Test points balance calculation performance
    - Test collection center proximity queries
    - Test statistics aggregation performance
    - Optimize slow queries with indexes
    - _Requirements: 22.4_

- [ ] 54. Final checkpoint - Complete system testing
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 55. Documentation and deployment preparation
  - [ ] 55.1 Create API documentation
    - Document all new API endpoints with request/response examples
    - Document authentication requirements
    - Document rate limits
    - Document error codes and messages
    - _Requirements: All API requirements_
  
  - [ ] 55.2 Create user documentation
    - Write user guide for navigation menu and features
    - Write guide for earning points and claiming rewards
    - Write guide for finding collection centers
    - Write guide for viewing statistics and history
    - _Requirements: 1, 2, 7, 8, 9, 10, 13_
  
  - [ ] 55.3 Create admin documentation
    - Write admin guide for dashboard usage
    - Write guide for collection center management
    - Write guide for bulk CSV import format
    - Write guide for events and gallery management
    - _Requirements: 12, 19, 20, 21_
  
  - [ ] 55.4 Create deployment documentation
    - Document database migration steps
    - Document environment variables and configuration
    - Document Redis cache setup
    - Document backup and recovery procedures
    - Document monitoring and alerting setup
    - _Requirements: 30_

- [ ] 56. Database migration and data seeding
  - [ ] 56.1 Create production migration script
    - Run database schema migrations
    - Seed default milestones (500, 1000 points)
    - Seed default product recommendations
    - Verify data integrity after migration
    - Create rollback script for safety
    - _Requirements: 7, 8, 9, 15_
  
  - [ ] 56.2 Create sample data for testing
    - Create sample collection centers across India
    - Create sample events for calendar
    - Create sample gallery images
    - Create sample user submissions with points
    - _Requirements: 4, 5, 12, 13_

- [ ] 57. Final integration and smoke testing
  - [ ] 57.1 Run smoke tests on staging environment
    - Test user registration and login
    - Test waste submission with classification
    - Test points award and milestone achievement
    - Test certificate generation
    - Test collection center discovery
    - Test admin dashboard access
    - Test all navigation menu items
    - _Requirements: All requirements_
  
  - [ ] 57.2 Verify all requirements met
    - Review requirements document
    - Verify each acceptance criterion is satisfied
    - Document any deviations or limitations
    - _Requirements: All requirements_

- [ ] 58. Final checkpoint - System ready for deployment
  - Ensure all tests pass, all documentation complete, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional testing tasks and can be skipped for faster MVP delivery
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at key milestones
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- Integration tests validate end-to-end flows across components
- Implementation follows user-facing-first approach to deliver value early
- Backend components are implemented before frontend to enable parallel frontend development
- Admin features are implemented last as they are lower priority than user features

## Requirements Coverage Summary

All 30 requirements are covered across the implementation tasks:
- Requirements 1-6: User navigation and information pages (Tasks 26-36)
- Requirements 7-11: Points and rewards system (Tasks 2-4, 12, 29-30)
- Requirements 12-13: Collection center management and discovery (Tasks 6, 14, 37, 42)
- Requirements 14-15: Waste classification and product recommendations (Tasks 7-8, 38)
- Requirements 16-17: Enhanced PDF report generation (Tasks 9, 17)
- Requirements 18-21: Admin dashboard and management (Tasks 20-21, 40-43)
- Requirement 22: Performance under load (Tasks 48, 53)
- Requirement 23: Data consistency and integrity (Tasks 2, 50)
- Requirements 24-25: Mobile responsiveness and accessibility (Tasks 45-46)
- Requirement 26: Error handling and user feedback (Task 47)
- Requirement 27: Data privacy and security (Tasks 21, 50)
- Requirement 28: Notification delivery (Tasks 3, 13, 31)
- Requirement 29: Report parsing (covered in Task 9 implementation)
- Requirement 30: System monitoring and health checks (Task 51)
