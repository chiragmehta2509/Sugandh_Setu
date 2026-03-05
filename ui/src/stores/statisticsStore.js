import { create } from 'zustand';

/**
 * Statistics Store
 * Manages user statistics and timeline data
 */
const useStatisticsStore = create((set, get) => ({
  // State
  userStatistics: null,
  timelineData: [],
  loading: false,
  error: null,
  lastFetch: null,
  
  // Cache TTL: 5 minutes
  CACHE_TTL: 5 * 60 * 1000,

  // Actions
  setUserStatistics: (stats) => set({ userStatistics: stats }),
  
  setTimelineData: (data) => set({ timelineData: data }),
  
  setLoading: (loading) => set({ loading }),
  
  setError: (error) => set({ error }),
  
  // Check if cache is valid
  isCacheValid: () => {
    const { lastFetch, CACHE_TTL } = get();
    if (!lastFetch) return false;
    return Date.now() - lastFetch < CACHE_TTL;
  },
  
  // Fetch user statistics from API
  fetchUserStatistics: async (api) => {
    const { isCacheValid } = get();
    
    // Return cached data if valid
    if (isCacheValid()) {
      return get().userStatistics;
    }
    
    set({ loading: true, error: null });
    
    try {
      const response = await api.get('/statistics/user');
      const stats = response.data;
      
      set({ 
        userStatistics: stats,
        timelineData: stats.timeline || [],
        loading: false,
        lastFetch: Date.now()
      });
      
      return stats;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch statistics',
        loading: false 
      });
      throw error;
    }
  },
  
  // Invalidate cache
  invalidateCache: () => set({ lastFetch: null }),
  
  // Reset store
  reset: () => set({
    userStatistics: null,
    timelineData: [],
    loading: false,
    error: null,
    lastFetch: null
  })
}));

export default useStatisticsStore;
