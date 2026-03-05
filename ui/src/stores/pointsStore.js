import { create } from 'zustand';

/**
 * Points Store
 * Manages user points balance, milestone progress, and transaction history
 */
const usePointsStore = create((set, get) => ({
  // State
  balance: 0,
  milestoneProgress: null,
  transactions: [],
  loading: false,
  error: null,
  lastFetch: null,
  
  // Cache TTL: 5 minutes
  CACHE_TTL: 5 * 60 * 1000,

  // Actions
  setBalance: (balance) => set({ balance }),
  
  setMilestoneProgress: (progress) => set({ milestoneProgress: progress }),
  
  setTransactions: (transactions) => set({ transactions }),
  
  setLoading: (loading) => set({ loading }),
  
  setError: (error) => set({ error }),
  
  // Check if cache is valid
  isCacheValid: () => {
    const { lastFetch, CACHE_TTL } = get();
    if (!lastFetch) return false;
    return Date.now() - lastFetch < CACHE_TTL;
  },
  
  // Fetch balance from API
  fetchBalance: async (api) => {
    const { isCacheValid } = get();
    
    // Return cached data if valid
    if (isCacheValid()) {
      return get().balance;
    }
    
    set({ loading: true, error: null });
    
    try {
      const response = await api.get('/points/balance');
      const balance = response.data.balance;
      
      set({ 
        balance, 
        loading: false,
        lastFetch: Date.now()
      });
      
      return balance;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch balance',
        loading: false 
      });
      throw error;
    }
  },
  
  // Fetch milestone progress from API
  fetchMilestoneProgress: async (api) => {
    set({ loading: true, error: null });
    
    try {
      const response = await api.get('/points/milestone-progress');
      const progress = response.data;
      
      set({ 
        milestoneProgress: progress,
        loading: false 
      });
      
      return progress;
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch milestone progress',
        loading: false 
      });
      throw error;
    }
  },
  
  // Fetch transaction history from API
  fetchTransactions: async (api, page = 1, startDate = null, endDate = null) => {
    set({ loading: true, error: null });
    
    try {
      const params = { page };
      if (startDate) params.start_date = startDate;
      if (endDate) params.end_date = endDate;
      
      const response = await api.get('/points/history', { params });
      const { transactions, pagination } = response.data;
      
      set({ 
        transactions,
        loading: false 
      });
      
      return { transactions, pagination };
    } catch (error) {
      set({ 
        error: error.response?.data?.error || 'Failed to fetch transactions',
        loading: false 
      });
      throw error;
    }
  },
  
  // Award points (optimistic update)
  awardPoints: (points, submissionId) => {
    const { balance, transactions } = get();
    
    // Optimistic update
    const newBalance = balance + points;
    const newTransaction = {
      id: `temp-${Date.now()}`,
      points,
      submission_id: submissionId,
      created_at: new Date().toISOString(),
      balance_after: newBalance,
      temporary: true
    };
    
    set({
      balance: newBalance,
      transactions: [newTransaction, ...transactions]
    });
  },
  
  // Invalidate cache
  invalidateCache: () => set({ lastFetch: null }),
  
  // Reset store
  reset: () => set({
    balance: 0,
    milestoneProgress: null,
    transactions: [],
    loading: false,
    error: null,
    lastFetch: null
  })
}));

export default usePointsStore;
