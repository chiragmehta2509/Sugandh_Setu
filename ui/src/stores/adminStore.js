import { create } from 'zustand';

/**
 * Admin Store
 * Manages platform statistics and engagement metrics for admin dashboard
 */
const useAdminStore = create((set, get) => ({
  // State
  platformStatistics: null,
  engagementMetrics: null,
  loading: false,
  error: null,
  lastFetchStats: null,
  lastFetchMetrics: null,
  
  // Cache TTL: Platform stats 1 minute, Engagement metrics 5 minutes
  STATS_CACHE_TTL: 1 * 60 * 1000,
  METRICS_CACHE_TTL: 5 * 60 * 1000,

  // Actions
  setPlatformStatistics: (stats) => set({ platformStatistics: stats }),
  
  setEngagementMetrics: (metrics) => set({ engagementMetrics: metrics }),
  
  setLoading: (loading) => set({ loading }),
  
  setError: (error) => set({ error }),
  
  // Check if stats cache is valid
  isStatsCacheValid: () => {
    const { lastFetchStats, STATS_CACHE_TTL } = get();
    if (!lastFetchStats) return false;
    return Date.now() - lastFetchStats < STATS_CACHE_TTL;
  },
  
  // Check if metrics cache is valid
  isMetricsCacheValid: () => {
    const { lastFetchMetrics, METRICS_CACHE_TTL } = get();
    if (!lastFetchMetrics) return false;
    return Date.now() - lastFetchMetrics < METRICS_CACHE_TTL;
  },
  
  // Fetch platform statistics from API
  fetchPlatformStatistics: async (api) => {
    const { isStatsCacheValid } = get();
    
    // Return cached data if valid
    if (isStatsCacheValid()) {
      return get().platformStatistics;
    }
    
    set({ loading: true, error: null });
    
    try {
      const response = await api.get('/admin/statistics');
      const stats = response.data;
      
      set({ 
        platformStatistics: stats,
        loading: false,
        lastFetchStats: Date.now()
      });
      
      return stats;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch platform statistics',
        loading: false 
      });
      throw error;
    }
  },
  
  // Fetch engagement metrics from API
  fetchEngagementMetrics: async (api, startDate = null, endDate = null) => {
    const { isMetricsCacheValid } = get();
    
    // Return cached data if valid and no date filters
    if (isMetricsCacheValid() && !startDate && !endDate) {
      return get().engagementMetrics;
    }
    
    set({ loading: true, error: null });
    
    try {
      const params = {};
      if (startDate) params.start_date = startDate;
      if (endDate) params.end_date = endDate;
      
      const response = await api.get('/admin/engagement', { params });
      const metrics = response.data;
      
      set({ 
        engagementMetrics: metrics,
        loading: false,
        lastFetchMetrics: Date.now()
      });
      
      return metrics;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch engagement metrics',
        loading: false 
      });
      throw error;
    }
  },
  
  // Invalidate cache
  invalidateCache: () => set({ 
    lastFetchStats: null,
    lastFetchMetrics: null
  }),
  
  // Reset store
  reset: () => set({
    platformStatistics: null,
    engagementMetrics: null,
    loading: false,
    error: null,
    lastFetchStats: null,
    lastFetchMetrics: null
  })
}));

export default useAdminStore;
