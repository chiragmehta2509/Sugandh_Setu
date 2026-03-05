# Admin Event Management Guide

## How to Add Event Details from Admin Side

### 🔐 Admin Access
1. **Login as Admin**: Use credentials `admin1` / `password123`
2. **Navigate to Admin Panel**: Go to http://localhost:3000/admin
3. **Access Event Management**: Click on "Event Management" in the admin sidebar

### 📝 Creating New Events

#### Step 1: Access Event Creation
- Click the **"Create Event"** button in the Event Management page
- This opens the comprehensive event creation form

#### Step 2: Fill Basic Information
**Required Fields:**
- **Event Title**: Enter a descriptive title (e.g., "Community Cleanup Drive - Area 5")
- **Event Type**: Select from dropdown:
  - 🧹 Cleanup Drives
  - 🎓 Workshops  
  - 📢 Awareness Campaigns
  - ♻️ Collection Drives
  - 📚 Training Programs
- **Description**: Detailed event description (minimum 50 characters)
- **Event Date**: Select the event date using date picker

**Optional Fields:**
- **Event Time**: Set start time (default: 09:00)
- **Duration**: Specify event length (e.g., "2 hours", "3-4 hours")
- **Location**: Event venue address
- **Max Participants**: Maximum number of attendees
- **Organizer**: Organization or person name (default: "SugandhSetu Team")
- **Contact Email**: Contact email address
- **Contact Phone**: Contact phone number
- **Event Image URL**: Link to event banner/image

#### Step 3: Add Event Requirements
- **Purpose**: List what participants need to bring or prepare
- **How to Add**:
  1. Type requirement in the input field
  2. Click "Add" button or press Enter
  3. Repeat for multiple requirements
- **Examples**:
  - "Gloves (provided if needed)"
  - "Water bottle"
  - "Comfortable clothing"
  - "Sun hat or cap"

#### Step 4: Add Event Benefits
- **Purpose**: List what participants will gain from attending
- **How to Add**:
  1. Type benefit in the input field
  2. Click "Add" button or press Enter
  3. Repeat for multiple benefits
- **Examples**:
  - "Community service points (50 points)"
  - "Certificate of participation"
  - "Refreshments and lunch provided"
  - "Networking with local farmers"

#### Step 5: Create Event Agenda
- **Purpose**: Detailed timeline of event activities
- **How to Add**:
  1. Select time using time picker
  2. Enter activity description
  3. Click "Add" button
  4. Repeat for each agenda item
- **Example Agenda**:
  - 09:00 - Registration and Welcome
  - 09:30 - Briefing on waste segregation
  - 10:00 - Community cleanup activity
  - 11:30 - Break and refreshments
  - 12:00 - Waste processing demonstration
  - 12:30 - Closing ceremony and certificates

#### Step 6: Save Event
- Click **"Create Event"** button to save
- Event will appear in the events list
- Users can now see and register for the event

### ✏️ Editing Existing Events

1. **Find Event**: Browse the events list in Event Management
2. **Click Edit**: Click the "Edit" button on the event card
3. **Modify Details**: Update any field as needed
4. **Save Changes**: Click "Update Event" to save changes

### 🗑️ Deleting Events

1. **Find Event**: Locate the event in the events list
2. **Click Delete**: Click the "Delete" button on the event card
3. **Confirm**: Confirm deletion in the popup dialog
4. **Event Removed**: Event is permanently deleted

### 📊 Event Management Features

#### Filter Events
- **All Events**: View all created events
- **Upcoming**: View only future events
- **Past**: View only completed events

#### Event Information Display
Each event card shows:
- Event type with icon
- Title and date/time
- Location and duration
- Participant count (registered/max)
- Description preview
- Edit/Delete actions

### 🎯 Best Practices

#### Event Title
- Be descriptive and specific
- Include location or area if relevant
- Use action words (e.g., "Join", "Participate", "Learn")

#### Description
- Explain the event purpose clearly
- Mention what participants will do
- Include any special instructions
- Keep it engaging and informative

#### Requirements
- List essential items participants need
- Mention if items will be provided
- Include skill level requirements if applicable
- Add safety requirements

#### Benefits
- Highlight tangible rewards (points, certificates)
- Mention learning opportunities
- Include networking benefits
- Add community impact

#### Agenda
- Create a realistic timeline
- Include buffer time between activities
- Add breaks for longer events
- Be specific about activities

### 🔄 Event Lifecycle

1. **Creation**: Admin creates event with all details
2. **Publication**: Event appears on user events page
3. **Registration**: Users can register for the event
4. **Management**: Admin can edit details as needed
5. **Completion**: Event status updates automatically after date

### 📱 User Experience

When you create an event, users will see:
- **Events List**: Event cards with key information
- **Event Details**: Full modal with all information when clicked
- **Registration**: One-click registration for logged-in users
- **Filtering**: Ability to filter by month, year, and type

### 🛠️ Technical Notes

- Events are stored in the backend database
- Real-time updates when events are modified
- Automatic registration status management
- Responsive design for mobile users
- Integration with user authentication system

### 📞 Support

If you encounter any issues:
1. Check browser console for error messages
2. Verify admin login credentials
3. Ensure all required fields are filled
4. Contact technical support if problems persist

---

**Quick Access URLs:**
- Admin Login: http://localhost:3000/login
- Admin Dashboard: http://localhost:3000/admin
- Event Management: http://localhost:3000/admin/events
- User Events View: http://localhost:3000/events