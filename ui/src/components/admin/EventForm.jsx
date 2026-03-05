import React, { useState, useEffect } from 'react';
import { validateEvent } from '../../utils/adminValidators';
import * as eventsAPI from '../../services/eventsAPI';
import './EventForm.css';

const EventForm = ({ event, onSubmit, onCancel }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    event_date: '',
    event_time: '09:00',
    event_type: 'cleanup',
    location: '',
    organizer: 'SugandhSetu Team',
    contact_info: 'admin@sugandhsetu.org',
    contact_phone: '+91-98765-43210',
    duration: '2 hours',
    max_participants: 50,
    requirements: [],
    benefits: ['Community service points', 'Certificate of participation', 'Refreshments provided'],
    agenda: [],
    image_url: ''
  });
  const [errors, setErrors] = useState({});
  const [eventTypes, setEventTypes] = useState([]);
  const [requirementInput, setRequirementInput] = useState('');
  const [benefitInput, setBenefitInput] = useState('');
  const [agendaInput, setAgendaInput] = useState({ time: '', activity: '' });

  useEffect(() => {
    loadEventTypes();
    if (event) {
      setFormData({
        ...event,
        requirements: event.requirements || [],
        benefits: event.benefits || ['Community service points', 'Certificate of participation', 'Refreshments provided'],
        agenda: event.agenda || []
      });
    }
  }, [event]);

  const loadEventTypes = async () => {
    try {
      const response = await eventsAPI.getEventTypes();
      setEventTypes(response.event_types || []);
    } catch (error) {
      console.error('Error loading event types:', error);
    }
  };

  const handleChange = (e) => {
    const { name, value, type } = e.target;
    setFormData(prev => ({ 
      ...prev, 
      [name]: type === 'number' ? parseInt(value) || 0 : value 
    }));
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  const addRequirement = () => {
    if (requirementInput.trim()) {
      setFormData(prev => ({
        ...prev,
        requirements: [...prev.requirements, requirementInput.trim()]
      }));
      setRequirementInput('');
    }
  };

  const removeRequirement = (index) => {
    setFormData(prev => ({
      ...prev,
      requirements: prev.requirements.filter((_, i) => i !== index)
    }));
  };

  const addBenefit = () => {
    if (benefitInput.trim()) {
      setFormData(prev => ({
        ...prev,
        benefits: [...prev.benefits, benefitInput.trim()]
      }));
      setBenefitInput('');
    }
  };

  const removeBenefit = (index) => {
    setFormData(prev => ({
      ...prev,
      benefits: prev.benefits.filter((_, i) => i !== index)
    }));
  };

  const addAgendaItem = () => {
    if (agendaInput.time && agendaInput.activity) {
      setFormData(prev => ({
        ...prev,
        agenda: [...prev.agenda, { ...agendaInput }]
      }));
      setAgendaInput({ time: '', activity: '' });
    }
  };

  const removeAgendaItem = (index) => {
    setFormData(prev => ({
      ...prev,
      agenda: prev.agenda.filter((_, i) => i !== index)
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const validationErrors = validateEvent(formData);
    
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }

    onSubmit(formData);
  };

  return (
    <div className="event-form-container">
      <form className="event-form" onSubmit={handleSubmit}>
        <h2>{event ? 'Edit Event' : 'Create Event'}</h2>
        
        <div className="form-row">
          <div className="form-group">
            <label htmlFor="title">Event Title *</label>
            <input
              type="text"
              id="title"
              name="title"
              value={formData.title}
              onChange={handleChange}
              className={errors.title ? 'error' : ''}
              placeholder="Enter event title"
            />
            {errors.title && <span className="error-message">{errors.title}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="event_type">Event Type *</label>
            <select
              id="event_type"
              name="event_type"
              value={formData.event_type}
              onChange={handleChange}
              className={errors.event_type ? 'error' : ''}
            >
              {eventTypes.map(type => (
                <option key={type.value} value={type.value}>
                  {type.icon} {type.label}
                </option>
              ))}
            </select>
            {errors.event_type && <span className="error-message">{errors.event_type}</span>}
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="description">Description *</label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleChange}
            rows="4"
            className={errors.description ? 'error' : ''}
            placeholder="Describe the event in detail"
          />
          {errors.description && <span className="error-message">{errors.description}</span>}
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="event_date">Event Date *</label>
            <input
              type="date"
              id="event_date"
              name="event_date"
              value={formData.event_date}
              onChange={handleChange}
              className={errors.event_date ? 'error' : ''}
            />
            {errors.event_date && <span className="error-message">{errors.event_date}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="event_time">Event Time</label>
            <input
              type="time"
              id="event_time"
              name="event_time"
              value={formData.event_time}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="duration">Duration</label>
            <input
              type="text"
              id="duration"
              name="duration"
              value={formData.duration}
              onChange={handleChange}
              placeholder="e.g., 2 hours, 3-4 hours"
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="location">Location</label>
            <input
              type="text"
              id="location"
              name="location"
              value={formData.location}
              onChange={handleChange}
              placeholder="Event venue address"
            />
          </div>

          <div className="form-group">
            <label htmlFor="max_participants">Max Participants</label>
            <input
              type="number"
              id="max_participants"
              name="max_participants"
              value={formData.max_participants}
              onChange={handleChange}
              min="1"
              placeholder="50"
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="organizer">Organizer</label>
            <input
              type="text"
              id="organizer"
              name="organizer"
              value={formData.organizer}
              onChange={handleChange}
              placeholder="Organization or person name"
            />
          </div>

          <div className="form-group">
            <label htmlFor="contact_info">Contact Email</label>
            <input
              type="email"
              id="contact_info"
              name="contact_info"
              value={formData.contact_info}
              onChange={handleChange}
              placeholder="contact@example.com"
            />
          </div>

          <div className="form-group">
            <label htmlFor="contact_phone">Contact Phone</label>
            <input
              type="tel"
              id="contact_phone"
              name="contact_phone"
              value={formData.contact_phone}
              onChange={handleChange}
              placeholder="+91-98765-43210"
            />
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="image_url">Event Image URL</label>
          <input
            type="url"
            id="image_url"
            name="image_url"
            value={formData.image_url}
            onChange={handleChange}
            placeholder="https://example.com/event-image.jpg"
          />
        </div>

        {/* Requirements Section */}
        <div className="form-section">
          <h3>Requirements</h3>
          <div className="list-input">
            <input
              type="text"
              value={requirementInput}
              onChange={(e) => setRequirementInput(e.target.value)}
              placeholder="Add a requirement"
              onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addRequirement())}
            />
            <button type="button" onClick={addRequirement} className="btn-add-item">
              Add
            </button>
          </div>
          <div className="list-items">
            {formData.requirements.map((req, index) => (
              <div key={index} className="list-item">
                <span>{req}</span>
                <button type="button" onClick={() => removeRequirement(index)} className="btn-remove">
                  ×
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Benefits Section */}
        <div className="form-section">
          <h3>Benefits</h3>
          <div className="list-input">
            <input
              type="text"
              value={benefitInput}
              onChange={(e) => setBenefitInput(e.target.value)}
              placeholder="Add a benefit"
              onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addBenefit())}
            />
            <button type="button" onClick={addBenefit} className="btn-add-item">
              Add
            </button>
          </div>
          <div className="list-items">
            {formData.benefits.map((benefit, index) => (
              <div key={index} className="list-item">
                <span>{benefit}</span>
                <button type="button" onClick={() => removeBenefit(index)} className="btn-remove">
                  ×
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Agenda Section */}
        <div className="form-section">
          <h3>Event Agenda</h3>
          <div className="agenda-input">
            <input
              type="time"
              value={agendaInput.time}
              onChange={(e) => setAgendaInput(prev => ({ ...prev, time: e.target.value }))}
              placeholder="Time"
            />
            <input
              type="text"
              value={agendaInput.activity}
              onChange={(e) => setAgendaInput(prev => ({ ...prev, activity: e.target.value }))}
              placeholder="Activity description"
              onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addAgendaItem())}
            />
            <button type="button" onClick={addAgendaItem} className="btn-add-item">
              Add
            </button>
          </div>
          <div className="agenda-items">
            {formData.agenda.map((item, index) => (
              <div key={index} className="agenda-item">
                <span className="agenda-time">{item.time}</span>
                <span className="agenda-activity">{item.activity}</span>
                <button type="button" onClick={() => removeAgendaItem(index)} className="btn-remove">
                  ×
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="form-actions">
          <button type="button" onClick={onCancel} className="btn-cancel">
            Cancel
          </button>
          <button type="submit" className="btn-submit">
            {event ? 'Update Event' : 'Create Event'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default EventForm;
