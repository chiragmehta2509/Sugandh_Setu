import { create } from 'zustand';

/**
 * Collection Center Store
 * Manages collection centers list and user location
 */
const useCollectionCenterStore = create((set, get) => ({
  // State
  centers: [],
  userLocation: null,
  loading: false,
  error: null,
  lastFetch: null,
  
  // Cache TTL: 5 minutes
  CACHE_TTL: 5 * 60 * 1000,

  // Actions
  setCenters: (centers) => set({ centers }),
  
  setUserLocation: (location) => set({ userLocation: location }),
  
  setLoading: (loading) => set({ loading }),
  
  setError: (error) => set({ error }),
  
  // Check if cache is valid
  isCacheValid: () => {
    const { lastFetch, CACHE_TTL } = get();
    if (!lastFetch) return false;
    return Date.now() - lastFetch < CACHE_TTL;
  },
  
  // Fetch collection centers from API
  fetchCenters: async (api, latitude = null, longitude = null) => {
    const { isCacheValid } = get();
    
    // Return cached data if valid and location hasn't changed
    if (isCacheValid()) {
      return get().centers;
    }
    
    set({ loading: true, error: null });
    
    try {
      const params = {};
      if (latitude !== null && longitude !== null) {
        params.latitude = latitude;
        params.longitude = longitude;
      }
      
      const response = await api.get('/collection-centers', { params });
      const centers = response.data.centers;
      
      set({ 
        centers,
        loading: false,
        lastFetch: Date.now()
      });
      
      return centers;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch collection centers',
        loading: false 
      });
      throw error;
    }
  },
  
  // Request user location
  requestUserLocation: () => {
    return new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        const error = 'Geolocation is not supported by your browser';
        set({ error });
        reject(new Error(error));
        return;
      }
      
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const location = {
            latitude: position.coords.latitude,
            longitude: position.coords.longitude
          };
          set({ userLocation: location, error: null });
          resolve(location);
        },
        (error) => {
          let errorMessage = 'Unable to retrieve your location';
          if (error.code === error.PERMISSION_DENIED) {
            errorMessage = 'Location permission denied';
          } else if (error.code === error.POSITION_UNAVAILABLE) {
            errorMessage = 'Location information unavailable';
          } else if (error.code === error.TIMEOUT) {
            errorMessage = 'Location request timed out';
          }
          set({ error: errorMessage });
          reject(new Error(errorMessage));
        }
      );
    });
  },
  
  // Invalidate cache
  invalidateCache: () => set({ lastFetch: null }),
  
  // Reset store
  reset: () => set({
    centers: [],
    userLocation: null,
    loading: false,
    error: null,
    lastFetch: null
  })
}));

export default useCollectionCenterStore;
