import { useEffect, useState } from 'react';
import { useTranslation } from '../hooks/useTranslation';
import { useAuthStore } from '../stores/authStore';
import * as eventsAPI from '../services/eventsAPI';
import './EventsPage.css';

const EventsPage = () => {
  const { t } = useTranslation();
  const { user } = useAuthStore();
  const [events, setEvents] = useState([]);
  const [eventTypes, setEventTypes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [showEventModal, setShowEventModal] = useState(false);
  const [registering, setRegistering] = useState(false);
  const [filters, setFilters] = useState({
    month: '',
    year: '',
    type: ''
  });

  useEffect(() => {
    loadEvents();
    loadEventTypes();
  }, [filters.month, filters.year, filters.type]);

  const loadEvents = async () => {
    setLoading(true);
    try {
      const response = await eventsAPI.getEvents(
        filters.month ? parseInt(filters.month) : null,
        filters.year ? parseInt(filters.year) : null,
        filters.type || null
      );
      setEvents(response.events || []);
    } catch (error) {
      console.error('Error loading events:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadEventTypes = async () => {
    try {
      const response = await eventsAPI.getEventTypes();
      setEventTypes(response.event_types || []);
    } catch (error) {
      console.error('Error loading event types:', error);
    }
  };

  const handleEventClick = async (event) => {
    try {
      const eventDetails = await eventsAPI.getEventDetails(event.id);
      setSelectedEvent(eventDetails);
      setShowEventModal(true);
    } catch (error) {
      console.error('Error loading event details:', error);
      setSelectedEvent(event);
      setShowEventModal(true);
    }
  };

  const handleRegister = async (eventId) => {
    if (!user) {
      alert('Please login to register for events');
      return;
    }

    setRegistering(true);
    try {
      const response = await eventsAPI.registerForEvent(eventId, {
        notes: '',
        emergency_contact: ''
      });
      
      if (response.success) {
        alert('Successfully registered for the event!');
        setShowEventModal(false);
        loadEvents(); // Refresh events to update registration count
      }
    } catch (error) {
      console.error('Error registering for event:', error);
      alert('Failed to register for event. Please try again.');
    } finally {
      setRegistering(false);
    }
  };

  const isToday = (dateStr) => {
    const today = new Date().toDateString();
    const eventDate = new Date(dateStr).toDateString();
    return today === eventDate;
  };

  const isPast = (dateStr) => {
    return new Date(dateStr) < new Date();
  };

  const getEventTypeIcon = (type) => {
    const typeObj = eventTypes.find(t => t.value === type);
    return typeObj ? typeObj.icon : '📅';
  };

  const getEventTypeLabel = (type) => {
    const typeObj = eventTypes.find(t => t.value === type);
    return typeObj ? typeObj.label : type;
  };

  const formatTime = (timeStr) => {
    if (!timeStr) return '';
    const [hours, minutes] = timeStr.split(':');
    const hour = parseInt(hours);
    const ampm = hour >= 12 ? 'PM' : 'AM';
    const displayHour = hour % 12 || 12;
    return `${displayHour}:${minutes} ${ampm}`;
  };

  return (
    <div className="events-page">
      <div className="events-header">
        <h1>{t('events')} Calendar</h1>
        <p>Discover and participate in community events, workshops, and cleanup drives</p>
      </div>

      <div className="events-filters">
        <select 
          value={filters.month} 
          onChange={(e) => setFilters({...filters, month: e.target.value})}
        >
          <option value="">All Months</option>
          {[...Array(12)].map((_, i) => (
            <option key={i + 1} value={i + 1}>
              {new Date(2000, i).toLocaleString('default', { month: 'long' })}
            </option>
          ))}
        </select>
        
        <input
          type="number"
          placeholder="Year"
          value={filters.year}
          onChange={(e) => setFilters({...filters, year: e.target.value})}
          min="2020"
          max="2030"
        />
        
        <select 
          value={filters.type} 
          onChange={(e) => setFilters({...filters, type: e.target.value})}
        >
          <option value="">All Types</option>
          {eventTypes.map((type) => (
            <option key={type.value} value={type.value}>
              {type.icon} {type.label}
            </option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="loading">Loading events...</div>
      ) : events.length > 0 ? (
        <div className="events-list">
          {events.map((event) => (
            <div
              key={event.id}
              className={`event-card ${isToday(event.event_date) ? 'today' : ''} ${
                isPast(event.event_date) ? 'past' : 'upcoming'
              }`}
              onClick={() => handleEventClick(event)}
            >
              <div className="event-date">
                <div className="date-day">
                  {new Date(event.event_date).getDate()}
                </div>
                <div className="date-month">
                  {new Date(event.event_date).toLocaleString('default', { month: 'short' })}
                </div>
              </div>
              
              <div className="event-details">
                <div className="event-header">
                  <div className="event-type">
                    <span className="type-icon">{getEventTypeIcon(event.event_type)}</span>
                    <span className="type-label">{getEventTypeLabel(event.event_type)}</span>
                  </div>
                  {event.event_time && (
                    <div className="event-time">
                      🕐 {formatTime(event.event_time)}
                    </div>
                  )}
                </div>
                
                <h3>{event.title}</h3>
                <p className="event-description">{event.description.substring(0, 120)}...</p>
                
                <div className="event-meta">
                  {event.location && (
                    <div className="meta-item">
                      <span className="meta-icon">📍</span>
                      <span>{event.location}</span>
                    </div>
                  )}
                  
                  {event.duration && (
                    <div className="meta-item">
                      <span className="meta-icon">⏱️</span>
                      <span>{event.duration}</span>
                    </div>
                  )}
                  
                  {event.max_participants && (
                    <div className="meta-item">
                      <span className="meta-icon">👥</span>
                      <span>{event.registered_participants}/{event.max_participants} registered</span>
                    </div>
                  )}
                </div>
                
                <div className="event-status">
                  <span className={`status-badge ${event.registration_status}`}>
                    {event.registration_status === 'open' ? 'Registration Open' :
                     event.registration_status === 'full' ? 'Event Full' : 'Registration Closed'}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="no-events">
          <div className="no-events-icon">📅</div>
          <h3>No events found</h3>
          <p>Try adjusting your filters or check back later for new events.</p>
        </div>
      )}

      {/* Event Details Modal */}
      {showEventModal && selectedEvent && (
        <div className="event-modal-overlay" onClick={() => setShowEventModal(false)}>
          <div className="event-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{selectedEvent.title}</h2>
              <button 
                className="close-btn" 
                onClick={() => setShowEventModal(false)}
              >
                ×
              </button>
            </div>
            
            <div className="modal-content">
              <div className="event-info-grid">
                <div className="info-item">
                  <strong>📅 Date:</strong> 
                  {new Date(selectedEvent.event_date).toLocaleDateString('en-US', {
                    weekday: 'long',
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric'
                  })}
                </div>
                
                {selectedEvent.event_time && (
                  <div className="info-item">
                    <strong>🕐 Time:</strong> {formatTime(selectedEvent.event_time)}
                  </div>
                )}
                
                {selectedEvent.location && (
                  <div className="info-item">
                    <strong>📍 Location:</strong> {selectedEvent.location}
                  </div>
                )}
                
                {selectedEvent.organizer && (
                  <div className="info-item">
                    <strong>👤 Organizer:</strong> {selectedEvent.organizer}
                  </div>
                )}
                
                {selectedEvent.duration && (
                  <div className="info-item">
                    <strong>⏱️ Duration:</strong> {selectedEvent.duration}
                  </div>
                )}
              </div>
              
              <div className="event-description-full">
                <h4>About This Event</h4>
                <p>{selectedEvent.description}</p>
              </div>
              
              {selectedEvent.requirements && selectedEvent.requirements.length > 0 && (
                <div className="event-requirements">
                  <h4>Requirements</h4>
                  <ul>
                    {selectedEvent.requirements.map((req, index) => (
                      <li key={index}>{req}</li>
                    ))}
                  </ul>
                </div>
              )}
              
              {selectedEvent.benefits && selectedEvent.benefits.length > 0 && (
                <div className="event-benefits">
                  <h4>Benefits</h4>
                  <ul>
                    {selectedEvent.benefits.map((benefit, index) => (
                      <li key={index}>{benefit}</li>
                    ))}
                  </ul>
                </div>
              )}
              
              {selectedEvent.agenda && selectedEvent.agenda.length > 0 && (
                <div className="event-agenda">
                  <h4>Event Agenda</h4>
                  <div className="agenda-list">
                    {selectedEvent.agenda.map((item, index) => (
                      <div key={index} className="agenda-item">
                        <span className="agenda-time">{item.time}</span>
                        <span className="agenda-activity">{item.activity}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              
              <div className="event-contact">
                <h4>Contact Information</h4>
                <p>📧 {selectedEvent.contact_info}</p>
                {selectedEvent.contact_phone && (
                  <p>📞 {selectedEvent.contact_phone}</p>
                )}
              </div>
              
              <div className="registration-section">
                {selectedEvent.max_participants && (
                  <div className="registration-info">
                    <span className="participants-count">
                      👥 {selectedEvent.registered_participants || 0}/{selectedEvent.max_participants} registered
                    </span>
                    <div className="progress-bar">
                      <div 
                        className="progress-fill" 
                        style={{
                          width: `${((selectedEvent.registered_participants || 0) / selectedEvent.max_participants) * 100}%`
                        }}
                      ></div>
                    </div>
                  </div>
                )}
                
                {!isPast(selectedEvent.event_date) && selectedEvent.registration_status === 'open' && (
                  <button 
                    className="register-btn"
                    onClick={() => handleRegister(selectedEvent.id)}
                    disabled={registering}
                  >
                    {registering ? 'Registering...' : 'Register for Event'}
                  </button>
                )}
                
                {selectedEvent.registration_status === 'full' && (
                  <div className="registration-full">
                    Event is full. Registration closed.
                  </div>
                )}
                
                {isPast(selectedEvent.event_date) && (
                  <div className="registration-closed">
                    This event has already occurred.
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default EventsPage;
