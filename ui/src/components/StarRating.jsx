import { useState } from 'react';
import PropTypes from 'prop-types';

function StarRating({ value, onChange, readonly = false, size = 'medium' }) {
  const [hoverValue, setHoverValue] = useState(0);

  const handleClick = (rating) => {
    if (!readonly && onChange) {
      onChange(rating);
    }
  };

  const handleMouseEnter = (rating) => {
    if (!readonly) {
      setHoverValue(rating);
    }
  };

  const handleMouseLeave = () => {
    if (!readonly) {
      setHoverValue(0);
    }
  };

  const getStarClass = (index) => {
    const rating = hoverValue || value;
    const baseClass = 'star';
    const sizeClass = `star-${size}`;
    const filledClass = index <= rating ? 'star-filled' : 'star-empty';
    const interactiveClass = !readonly ? 'star-interactive' : '';
    
    return `${baseClass} ${sizeClass} ${filledClass} ${interactiveClass}`.trim();
  };

  return (
    <div 
      className="star-rating"
      role="radiogroup"
      aria-label="Rating"
      onMouseLeave={handleMouseLeave}
    >
      {[1, 2, 3, 4, 5].map((star) => (
        <button
          key={star}
          type="button"
          className={getStarClass(star)}
          onClick={() => handleClick(star)}
          onMouseEnter={() => handleMouseEnter(star)}
          disabled={readonly}
          aria-label={`${star} star${star !== 1 ? 's' : ''}`}
          aria-checked={value === star}
          role="radio"
        >
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="currentColor"
            className="star-icon"
          >
            <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" />
          </svg>
        </button>
      ))}
    </div>
  );
}

StarRating.propTypes = {
  value: PropTypes.number.isRequired,
  onChange: PropTypes.func,
  readonly: PropTypes.bool,
  size: PropTypes.oneOf(['small', 'medium', 'large']),
};

export default StarRating;
