import React, { useState, useEffect } from 'react';
import * as eventsAPI from '../../services/eventsAPI';
import EventForm from '../../components/admin/EventForm';
import ConfirmDialog from '../../components/admin/ConfirmDialog';
import './EventManagementPage.css';

const EventManagementPage = () => {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingEvent, setEditingEvent] = useState(null);
  const [deleteDialog, setDeleteDialog] = useState({ isOpen: false, event: null });
  const [error, setError] = useState(null);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchEvents();
  }, []);

  const fetchEvents = async () => {
    try {
      setLoading(true);
      const response = await eventsAPI.getEvents();
      setEvents(response.events || []);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (data) => {
    try {
      await eventsAPI.createEvent(data);
      await fetchEvents();
      setShowForm(false);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleUpdate = async (data) => {
    try {
      await eventsAPI.updateEvent(editingEvent.id, data);
      await fetchEvents();
      setShowForm(false);
      setEditingEvent(null);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async () => {
    try {
      await eventsAPI.deleteEvent(deleteDialog.event.id);
      await fetchEvents();
      setDeleteDialog({ isOpen: false, event: null });
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleEdit = (event) => {
    setEditingEvent(event);
    setShowForm(true);
  };

  const isPastEvent = (eventDate) => {
    return new Date(eventDate) < new Date();
  };

  const getEventTypeIcon = (type) => {
    const typeIcons = {
      'cleanup': '🧹',
      'workshop': '🎓',
      'awareness': '📢',
      'collection': '♻️',
      'training': '📚'
    };
    return typeIcons[type] || '📅';
  };

  const filteredEvents = events.filter(event => {
    if (filter === 'upcoming') return !isPastEvent(event.event_date);
    if (filter === 'past') return isPastEvent(event.event_date);
    return true;
  });

  if (showForm) {
    return (
      <EventForm
        event={editingEvent}
        onSubmit={editingEvent ? handleUpdate : handleCreate}
        onCancel={() => {
          setShowForm(false);
          setEditingEvent(null);
        }}
      />
    );
  }

  return (
    <div className="event-management-page">
      <div className="management-header">
        <h1>Event Management</h1>
        <button onClick={() => setShowForm(true)} className="btn-add">
          Create Event
        </button>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="filter-controls">
        <button 
          onClick={() => setFilter('all')} 
          className={filter === 'all' ? 'active' : ''}
        >
          All Events ({events.length})
        </button>
        <button 
          onClick={() => setFilter('upcoming')} 
          className={filter === 'upcoming' ? 'active' : ''}
        >
          Upcoming ({events.filter(e => !isPastEvent(e.event_date)).length})
        </button>
        <button 
          onClick={() => setFilter('past')} 
          className={filter === 'past' ? 'active' : ''}
        >
          Past ({events.filter(e => isPastEvent(e.event_date)).length})
        </button>
      </div>

      {loading ? (
        <div className="loading">Loading events...</div>
      ) : (
        <div className="events-grid">
          {filteredEvents.length > 0 ? (
            filteredEvents.map(event => (
              <div key={event.id} className={`event-card ${isPastEvent(event.event_date) ? 'past' : ''}`}>
                {event.image_url && (
                  <img src={event.image_url} alt={event.title} className="event-image" />
                )}
                <div className="event-content">
                  <div className="event-type">
                    {getEventTypeIcon(event.event_type)} {event.event_type}
                  </div>
                  <h3>{event.title}</h3>
                  <p className="event-date">
                    📅 {new Date(event.event_date).toLocaleDateString()}
                    {event.event_time && ` at ${event.event_time}`}
                  </p>
                  {event.location && <p className="event-location">📍 {event.location}</p>}
                  {event.duration && <p className="event-duration">⏱️ {event.duration}</p>}
                  {event.max_participants && (
                    <p className="event-participants">
                      👥 {event.registered_participants || 0}/{event.max_participants} registered
                    </p>
                  )}
                  <p className="event-description">{event.description.substring(0, 120)}...</p>
                  <div className="event-actions">
                    <button onClick={() => handleEdit(event)} className="btn-edit">
                      Edit
                    </button>
                    <button 
                      onClick={() => setDeleteDialog({ isOpen: true, event })} 
                      className="btn-delete"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            ))
          ) : (
            <div className="no-events">
              <div className="no-events-icon">📅</div>
              <h3>No events found</h3>
              <p>
                {filter === 'all' 
                  ? 'Create your first event to get started.' 
                  : `No ${filter} events found.`
                }
              </p>
            </div>
          )}
        </div>
      )}

      <ConfirmDialog
        isOpen={deleteDialog.isOpen}
        title="Delete Event"
        message={`Are you sure you want to delete "${deleteDialog.event?.title}"?`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialog({ isOpen: false, event: null })}
        confirmText="Delete"
        danger
      />
    </div>
  );
};

export default EventManagementPage;
