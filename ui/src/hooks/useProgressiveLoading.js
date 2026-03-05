import { useState, useEffect, useCallback } from 'react';

/**
 * useProgressiveLoading - Hook for loading large datasets progressively
 * Implements pagination and incremental loading for better performance
 * 
 * @param {Function} fetchFunction - Function to fetch data (receives page, pageSize)
 * @param {Object} options - Configuration options
 * @returns {Object} Loading state and controls
 */
function useProgressiveLoading(fetchFunction, options = {}) {
  const {
    pageSize = 20,
    initialLoad = true,
    autoLoadMore = false,
    threshold = 0.8 // Load more when 80% scrolled
  } = options;

  const [data, setData] = useState([]);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const [error, setError] = useState(null);
  const [totalCount, setTotalCount] = useState(0);

  /**
   * Load data for a specific page
   */
  const loadPage = useCallback(async (pageNum) => {
    if (loading || !hasMore) return;

    setLoading(true);
    setError(null);

    try {
      const result = await fetchFunction(pageNum, pageSize);
      
      const newData = result.data || result;
      const total = result.total || result.totalCount || 0;

      setData((prev) => {
        // Avoid duplicates
        const existingIds = new Set(prev.map((item) => item.id));
        const uniqueNewData = newData.filter((item) => !existingIds.has(item.id));
        return [...prev, ...uniqueNewData];
      });

      setTotalCount(total);
      setHasMore(newData.length === pageSize && (total === 0 || data.length + newData.length < total));
      setPage(pageNum);
    } catch (err) {
      setError(err.message || 'Failed to load data');
      console.error('Progressive loading error:', err);
    } finally {
      setLoading(false);
    }
  }, [fetchFunction, pageSize, loading, hasMore, data.length]);

  /**
   * Load next page
   */
  const loadMore = useCallback(() => {
    if (!loading && hasMore) {
      loadPage(page + 1);
    }
  }, [page, loading, hasMore, loadPage]);

  /**
   * Reset and reload from beginning
   */
  const reload = useCallback(() => {
    setData([]);
    setPage(0);
    setHasMore(true);
    setError(null);
    loadPage(1);
  }, [loadPage]);

  /**
   * Handle scroll for auto-loading
   */
  const handleScroll = useCallback((e) => {
    if (!autoLoadMore || loading || !hasMore) return;

    const { scrollTop, scrollHeight, clientHeight } = e.target;
    const scrollPercentage = (scrollTop + clientHeight) / scrollHeight;

    if (scrollPercentage >= threshold) {
      loadMore();
    }
  }, [autoLoadMore, loading, hasMore, threshold, loadMore]);

  // Initial load
  useEffect(() => {
    if (initialLoad && data.length === 0 && !loading) {
      loadPage(1);
    }
  }, [initialLoad, data.length, loading, loadPage]);

  return {
    data,
    loading,
    error,
    hasMore,
    page,
    totalCount,
    loadMore,
    reload,
    handleScroll,
    progress: totalCount > 0 ? Math.round((data.length / totalCount) * 100) : 0
  };
}

export default useProgressiveLoading;
