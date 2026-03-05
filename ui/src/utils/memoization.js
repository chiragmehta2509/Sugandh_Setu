import { memo } from 'react';

/**
 * Memoization utilities for React components
 * Helps prevent unnecessary re-renders
 */

/**
 * Deep comparison function for props
 * @param {Object} prevProps - Previous props
 * @param {Object} nextProps - Next props
 * @returns {boolean} True if props are equal
 */
export function deepEqual(prevProps, nextProps) {
  const prevKeys = Object.keys(prevProps);
  const nextKeys = Object.keys(nextProps);

  if (prevKeys.length !== nextKeys.length) {
    return false;
  }

  for (const key of prevKeys) {
    const prevValue = prevProps[key];
    const nextValue = nextProps[key];

    // Skip function comparisons (always consider them equal)
    if (typeof prevValue === 'function' && typeof nextValue === 'function') {
      continue;
    }

    // Deep comparison for objects and arrays
    if (typeof prevValue === 'object' && typeof nextValue === 'object') {
      if (JSON.stringify(prevValue) !== JSON.stringify(nextValue)) {
        return false;
      }
    } else if (prevValue !== nextValue) {
      return false;
    }
  }

  return true;
}

/**
 * Shallow comparison function for props
 * @param {Object} prevProps - Previous props
 * @param {Object} nextProps - Next props
 * @returns {boolean} True if props are equal
 */
export function shallowEqual(prevProps, nextProps) {
  const prevKeys = Object.keys(prevProps);
  const nextKeys = Object.keys(nextProps);

  if (prevKeys.length !== nextKeys.length) {
    return false;
  }

  for (const key of prevKeys) {
    if (prevProps[key] !== nextProps[key]) {
      return false;
    }
  }

  return true;
}

/**
 * Create a memoized component with custom comparison
 * @param {React.Component} Component - Component to memoize
 * @param {Function} areEqual - Custom comparison function
 * @returns {React.Component} Memoized component
 */
export function memoize(Component, areEqual = shallowEqual) {
  return memo(Component, areEqual);
}

/**
 * Create a memoized component with deep comparison
 * @param {React.Component} Component - Component to memoize
 * @returns {React.Component} Memoized component
 */
export function memoizeDeep(Component) {
  return memo(Component, deepEqual);
}

/**
 * Memoize only specific props
 * @param {React.Component} Component - Component to memoize
 * @param {string[]} propsToCompare - Props to compare
 * @returns {React.Component} Memoized component
 */
export function memoizeProps(Component, propsToCompare) {
  return memo(Component, (prevProps, nextProps) => {
    for (const prop of propsToCompare) {
      if (prevProps[prop] !== nextProps[prop]) {
        return false;
      }
    }
    return true;
  });
}

export default {
  deepEqual,
  shallowEqual,
  memoize,
  memoizeDeep,
  memoizeProps
};
