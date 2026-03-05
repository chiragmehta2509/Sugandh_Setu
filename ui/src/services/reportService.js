import apiClient from './api';

export const reportService = {
  async generateAnalysisReport(analysisId, format = 'json', language = 'en') {
    const response = await apiClient.post('/reports/analysis', {
      analysis_id: analysisId,
      format,
      language,
    });
    return response.data;
  },

  async generateActivityReport(userId, timePeriod, format = 'json', page = 1, pageSize = 1000) {
    const response = await apiClient.post('/reports/activity', {
      user_id: userId,
      time_period: timePeriod,
      format,
      page,
      page_size: pageSize,
    });
    return response.data;
  },

  async generateEnvironmentalReport(geographicLevel, regionId, timePeriod, format = 'json') {
    const response = await apiClient.post('/reports/environmental', {
      geographic_level: geographicLevel,
      region_id: regionId,
      time_period: timePeriod,
      format,
    });
    return response.data;
  },

  async downloadReport(reportId) {
    const response = await apiClient.get(`/reports/download/${reportId}`, {
      responseType: 'blob',
    });
    return response.data;
  },

  async listReports(filters = {}, page = 1, pageSize = 20) {
    const params = {
      page,
      page_size: pageSize,
      ...filters,
    };
    const response = await apiClient.get('/reports', { params });
    return response.data;
  },

  async getReportById(reportId) {
    const response = await apiClient.get(`/reports/${reportId}`);
    return response.data;
  },
};
