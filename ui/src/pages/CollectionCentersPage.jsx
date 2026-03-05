import { useEffect, useState } from 'react';
import useCollectionCenterStore from '../stores/collectionCenterStore';
import api from '../services/api';
import './CollectionCentersPage.css';

const CollectionCentersPage = () => {
  const { centers, userLocation, loading, error, fetchCenters, requestUserLocation } = useCollectionCenterStore();
  const [locationRequested, setLocationRequested] = useState(false);

  useEffect(() => {
    loadCenters();
  }, []);

  const loadCenters = async () => {
    try {
      const location = await requestUserLocation();
      setLocationRequested(true);
      await fetchCenters(api, location.latitude, location.longitude);
    } catch (err) {
      // Location denied, load centers without location
      setLocationRequested(true);
      await fetchCenters(api);
    }
  };

  const getDirections = (center) => {
    const url = `https://www.google.com/maps/dir/?api=1&destination=${center.latitude},${center.longitude}`;
    window.open(url, '_blank');
  };

  return (
    <div className="collection-centers-page">
      <h1>Collection Centers</h1>

      {!userLocation && locationRequested && (
        <div className="info-banner">
          <p>📍 Location access denied. Centers are shown in alphabetical order.</p>
        </div>
      )}

      {loading ? (
        <div className="loading">Loading collection centers...</div>
      ) : error ? (
        <div className="error">{error}</div>
      ) : centers.length > 0 ? (
        <div className="centers-list">
          {centers.map((center) => (
            <div key={center.id} className="center-card">
              <div className="center-header">
                <h3>{center.name}</h3>
                {center.distance_km && (
                  <span className="distance-badge">{center.distance_km.toFixed(1)} km</span>
                )}
              </div>
              <div className="center-details">
                <p className="center-address">{center.address}</p>
                <p className="center-contact">📞 {center.contact_number}</p>
                <p className="center-hours">🕒 {center.operating_hours}</p>
              </div>
              <button className="directions-btn" onClick={() => getDirections(center)}>
                Get Directions
              </button>
            </div>
          ))}
        </div>
      ) : (
        <div className="no-centers">No collection centers found</div>
      )}
    </div>
  );
};

export default CollectionCentersPage;
