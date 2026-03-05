/**
 * Performance Monitoring Utilities
 * Tracks and reports performance metrics for optimization
 */

class PerformanceMonitor {
  constructor() {
    this.metrics = {};
    this.marks = {};
  }

  /**
   * Mark the start of a performance measurement
   * @param {string} name - Measurement name
   */
  mark(name) {
    this.marks[name] = performance.now();
  }

  /**
   * Measure time since mark
   * @param {string} name - Measurement name
   * @returns {number} Duration in milliseconds
   */
  measure(name) {
    if (!this.marks[name]) {
      console.warn(`No mark found for: ${name}`);
      return 0;
    }

    const duration = performance.now() - this.marks[name];
    
    if (!this.metrics[name]) {
      this.metrics[name] = [];
    }
    
    this.metrics[name].push(duration);
    delete this.marks[name];
    
    return duration;
  }

  /**
   * Get statistics for a metric
   * @param {string} name - Metric name
   * @returns {Object} Statistics (avg, min, max, count)
   */
  getStats(name) {
    const values = this.metrics[name] || [];
    
    if (values.length === 0) {
      return null;
    }

    const sum = values.reduce((a, b) => a + b, 0);
    const avg = sum / values.length;
    const min = Math.min(...values);
    const max = Math.max(...values);

    return {
      avg: Math.round(avg * 100) / 100,
      min: Math.round(min * 100) / 100,
      max: Math.round(max * 100) / 100,
      count: values.length
    };
  }

  /**
   * Get all metrics
   * @returns {Object} All metrics with statistics
   */
  getAllStats() {
    const stats = {};
    
    Object.keys(this.metrics).forEach((name) => {
      stats[name] = this.getStats(name);
    });
    
    return stats;
  }

  /**
   * Clear all metrics
   */
  clear() {
    this.metrics = {};
    this.marks = {};
  }

  /**
   * Log metrics to console
   */
  log() {
    console.table(this.getAllStats());
  }
}

// Singleton instance
const monitor = new PerformanceMonitor();

/**
 * Get Web Vitals metrics
 * @returns {Promise<Object>} Web Vitals data
 */
export async function getWebVitals() {
  if (!('PerformanceObserver' in window)) {
    return null;
  }

  const vitals = {};

  // Largest Contentful Paint (LCP)
  try {
    const lcpObserver = new PerformanceObserver((list) => {
      const entries = list.getEntries();
      const lastEntry = entries[entries.length - 1];
      vitals.lcp = Math.round(lastEntry.renderTime || lastEntry.loadTime);
    });
    lcpObserver.observe({ entryTypes: ['largest-contentful-paint'] });
  } catch (e) {
    console.warn('LCP observation failed:', e);
  }

  // First Input Delay (FID)
  try {
    const fidObserver = new PerformanceObserver((list) => {
      const entries = list.getEntries();
      entries.forEach((entry) => {
        vitals.fid = Math.round(entry.processingStart - entry.startTime);
      });
    });
    fidObserver.observe({ entryTypes: ['first-input'] });
  } catch (e) {
    console.warn('FID observation failed:', e);
  }

  // Cumulative Layout Shift (CLS)
  try {
    let clsValue = 0;
    const clsObserver = new PerformanceObserver((list) => {
      const entries = list.getEntries();
      entries.forEach((entry) => {
        if (!entry.hadRecentInput) {
          clsValue += entry.value;
          vitals.cls = Math.round(clsValue * 1000) / 1000;
        }
      });
    });
    clsObserver.observe({ entryTypes: ['layout-shift'] });
  } catch (e) {
    console.warn('CLS observation failed:', e);
  }

  return vitals;
}

/**
 * Get navigation timing metrics
 * @returns {Object} Navigation timing data
 */
export function getNavigationTiming() {
  if (!performance.timing) {
    return null;
  }

  const timing = performance.timing;
  const navigation = {
    // Page load time
    pageLoad: timing.loadEventEnd - timing.navigationStart,
    // DNS lookup time
    dns: timing.domainLookupEnd - timing.domainLookupStart,
    // TCP connection time
    tcp: timing.connectEnd - timing.connectStart,
    // Time to first byte
    ttfb: timing.responseStart - timing.navigationStart,
    // DOM processing time
    domProcessing: timing.domComplete - timing.domLoading,
    // Resource loading time
    resourceLoad: timing.loadEventEnd - timing.domContentLoadedEventEnd
  };

  return navigation;
}

/**
 * Get resource timing metrics
 * @returns {Array} Resource timing data
 */
export function getResourceTiming() {
  if (!performance.getEntriesByType) {
    return [];
  }

  const resources = performance.getEntriesByType('resource');
  
  return resources.map((resource) => ({
    name: resource.name,
    type: resource.initiatorType,
    duration: Math.round(resource.duration),
    size: resource.transferSize || 0
  }));
}

/**
 * Get bundle size information
 * @returns {Object} Bundle size data
 */
export function getBundleSize() {
  const resources = getResourceTiming();
  
  const scripts = resources.filter((r) => r.type === 'script');
  const styles = resources.filter((r) => r.type === 'css' || r.type === 'link');
  
  const totalScriptSize = scripts.reduce((sum, r) => sum + r.size, 0);
  const totalStyleSize = styles.reduce((sum, r) => sum + r.size, 0);
  
  return {
    scripts: {
      count: scripts.length,
      size: totalScriptSize,
      sizeKB: Math.round(totalScriptSize / 1024)
    },
    styles: {
      count: styles.length,
      size: totalStyleSize,
      sizeKB: Math.round(totalStyleSize / 1024)
    },
    total: {
      size: totalScriptSize + totalStyleSize,
      sizeKB: Math.round((totalScriptSize + totalStyleSize) / 1024)
    }
  };
}

/**
 * Report performance metrics
 * @param {Object} customMetrics - Additional custom metrics
 */
export function reportPerformance(customMetrics = {}) {
  const report = {
    timestamp: new Date().toISOString(),
    navigation: getNavigationTiming(),
    resources: getResourceTiming(),
    bundleSize: getBundleSize(),
    custom: monitor.getAllStats(),
    ...customMetrics
  };

  console.group('Performance Report');
  console.log('Navigation Timing:', report.navigation);
  console.log('Bundle Size:', report.bundleSize);
  console.log('Custom Metrics:', report.custom);
  console.groupEnd();

  return report;
}

/**
 * Monitor component render time
 * @param {string} componentName - Component name
 * @returns {Function} Cleanup function
 */
export function monitorComponentRender(componentName) {
  monitor.mark(`${componentName}-render`);
  
  return () => {
    const duration = monitor.measure(`${componentName}-render`);
    
    if (duration > 16) { // More than one frame (60fps)
      console.warn(`Slow render: ${componentName} took ${duration}ms`);
    }
  };
}

export default monitor;
