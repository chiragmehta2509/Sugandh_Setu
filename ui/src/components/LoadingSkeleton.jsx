import PropTypes from 'prop-types';
import '../styles/loading-skeleton.css';

/**
 * LoadingSkeleton - Provides visual feedback during content loading
 * Improves perceived performance with skeleton screens
 */
function LoadingSkeleton({ variant = 'text', width, height, count = 1, className = '' }) {
  const skeletons = Array.from({ length: count }, (_, i) => i);

  const getSkeletonClass = () => {
    const baseClass = 'skeleton';
    const variantClass = `skeleton-${variant}`;
    return `${baseClass} ${variantClass} ${className}`;
  };

  const getStyle = () => {
    const style = {};
    if (width) style.width = typeof width === 'number' ? `${width}px` : width;
    if (height) style.height = typeof height === 'number' ? `${height}px` : height;
    return style;
  };

  return (
    <>
      {skeletons.map((index) => (
        <div
          key={index}
          className={getSkeletonClass()}
          style={getStyle()}
          aria-label="Loading..."
          role="status"
        />
      ))}
    </>
  );
}

LoadingSkeleton.propTypes = {
  variant: PropTypes.oneOf(['text', 'circular', 'rectangular', 'card']),
  width: PropTypes.oneOfType([PropTypes.number, PropTypes.string]),
  height: PropTypes.oneOfType([PropTypes.number, PropTypes.string]),
  count: PropTypes.number,
  className: PropTypes.string
};

/**
 * CardSkeleton - Skeleton for card components
 */
export function CardSkeleton({ count = 1 }) {
  return (
    <>
      {Array.from({ length: count }, (_, i) => (
        <div key={i} className="skeleton-card">
          <LoadingSkeleton variant="rectangular" height={200} />
          <div className="skeleton-card-content">
            <LoadingSkeleton variant="text" width="60%" />
            <LoadingSkeleton variant="text" width="80%" />
            <LoadingSkeleton variant="text" width="40%" />
          </div>
        </div>
      ))}
    </>
  );
}

CardSkeleton.propTypes = {
  count: PropTypes.number
};

/**
 * ListSkeleton - Skeleton for list items
 */
export function ListSkeleton({ count = 5 }) {
  return (
    <div className="skeleton-list">
      {Array.from({ length: count }, (_, i) => (
        <div key={i} className="skeleton-list-item">
          <LoadingSkeleton variant="circular" width={40} height={40} />
          <div className="skeleton-list-content">
            <LoadingSkeleton variant="text" width="70%" />
            <LoadingSkeleton variant="text" width="50%" />
          </div>
        </div>
      ))}
    </div>
  );
}

ListSkeleton.propTypes = {
  count: PropTypes.number
};

/**
 * TableSkeleton - Skeleton for table rows
 */
export function TableSkeleton({ rows = 5, columns = 4 }) {
  return (
    <div className="skeleton-table">
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="skeleton-table-row">
          {Array.from({ length: columns }, (_, j) => (
            <div key={j} className="skeleton-table-cell">
              <LoadingSkeleton variant="text" />
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}

TableSkeleton.propTypes = {
  rows: PropTypes.number,
  columns: PropTypes.number
};

export default LoadingSkeleton;
