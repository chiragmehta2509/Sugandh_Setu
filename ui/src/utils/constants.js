export const ROLES = {
  FARMER: 'farmer',
  COOPERATIVE_ADMIN: 'cooperative_admin',
  STAKEHOLDER: 'stakeholder',
};

export const PERMISSIONS = {
  UPLOAD_IMAGE: 'upload_image',
  VIEW_OWN_RESULTS: 'view_own_results',
  SUBMIT_FEEDBACK: 'submit_feedback',
  EXPORT_OWN_DATA: 'export_own_data',
  VIEW_ACTIVITY_REPORTS: 'view_activity_reports',
  MANAGE_MEMBERS: 'manage_members',
  EXPORT_COOPERATIVE_DATA: 'export_cooperative_data',
  VIEW_STATISTICS: 'view_statistics',
  VIEW_ENVIRONMENTAL_REPORTS: 'view_environmental_reports',
  VIEW_AGGREGATE_STATS: 'view_aggregate_stats',
  VIEW_TRENDS: 'view_trends',
};

export const REPORT_FORMATS = {
  PDF: 'pdf',
  JSON: 'json',
  CSV: 'csv',
};

export const TIME_PERIODS = {
  DAILY: 'daily',
  WEEKLY: 'weekly',
  MONTHLY: 'monthly',
  CUSTOM: 'custom',
};

export const GEOGRAPHIC_LEVELS = {
  REGION: 'region',
  DISTRICT: 'district',
  STATE: 'state',
};

export const IMAGE_VALIDATION = {
  ALLOWED_FORMATS: ['image/jpeg', 'image/png', 'image/webp'],
  MIN_SIZE: 10 * 1024, // 10KB
  MAX_SIZE: 10 * 1024 * 1024, // 10MB
  MIN_DIMENSIONS: { width: 640, height: 480 },
  MAX_DIMENSIONS: { width: 4096, height: 4096 },
};

export const GPS_VALIDATION = {
  INDIA_BOUNDS: {
    LAT_MIN: 8.0,
    LAT_MAX: 37.0,
    LON_MIN: 68.0,
    LON_MAX: 97.0,
  },
  MAX_ACCURACY_METERS: 100,
  MAX_TIMESTAMP_AGE_HOURS: 24,
};

export const SUPPORTED_LANGUAGES = [
  { code: 'en', name: 'English' },
  { code: 'hi', name: 'Hindi' },
  { code: 'ta', name: 'Tamil' },
  { code: 'te', name: 'Telugu' },
  { code: 'bn', name: 'Bengali' },
  { code: 'mr', name: 'Marathi' },
  { code: 'gu', name: 'Gujarati' },
  { code: 'kn', name: 'Kannada' },
  { code: 'ml', name: 'Malayalam' },
  { code: 'pa', name: 'Punjabi' },
];
