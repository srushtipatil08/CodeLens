import axios from 'axios';
import {
  AnalysisSummary,
  AnalysisDetail,
  Finding,
  FileRecord,
  RiskPrediction,
  FailurePath,
  ArchitectureRecommendation,
  ScalabilitySimulation,
  MLStatus
} from '../types';

const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const api = {
  // Health
  checkHealth: async () => {
    const res = await apiClient.get('/health');
    return res.data;
  },

  // Analysis Upload & Execution
  uploadZip: async (file: File): Promise<AnalysisSummary> => {
    const formData = new FormData();
    formData.append('file', file);
    const res = await apiClient.post<AnalysisSummary>('/analyze/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  },

  analyzeLocal: async (directoryPath: string): Promise<AnalysisSummary> => {
    const res = await apiClient.post<AnalysisSummary>('/analyze/local', { directory_path: directoryPath });
    return res.data;
  },

  analyzeDemo: async (): Promise<AnalysisSummary> => {
    const res = await apiClient.post<AnalysisSummary>('/analyze/demo');
    return res.data;
  },

  // History & Details
  getHistory: async (): Promise<AnalysisSummary[]> => {
    const res = await apiClient.get<AnalysisSummary[]>('/history');
    return res.data;
  },

  getAnalysis: async (id: string): Promise<AnalysisDetail> => {
    const res = await apiClient.get<AnalysisDetail>(`/analysis/${id}`);
    return res.data;
  },

  getFindings: async (
    id: string,
    filters?: { severity?: string; category?: string; file_path?: string }
  ): Promise<Finding[]> => {
    const res = await apiClient.get<Finding[]>(`/analysis/${id}/findings`, { params: filters });
    return res.data;
  },

  getFiles: async (id: string): Promise<FileRecord[]> => {
    const res = await apiClient.get<FileRecord[]>(`/analysis/${id}/files`);
    return res.data;
  },

  getFileDetail: async (analysisId: string, fileId: string): Promise<FileRecord> => {
    const res = await apiClient.get<FileRecord>(`/analysis/${analysisId}/files/${fileId}`);
    return res.data;
  },

  getRisk: async (id: string): Promise<RiskPrediction[]> => {
    const res = await apiClient.get<RiskPrediction[]>(`/analysis/${id}/risk`);
    return res.data;
  },

  getFailurePaths: async (id: string): Promise<FailurePath[]> => {
    const res = await apiClient.get<FailurePath[]>(`/analysis/${id}/failure-paths`);
    return res.data;
  },

  getArchitecture: async (id: string): Promise<ArchitectureRecommendation[]> => {
    const res = await apiClient.get<ArchitectureRecommendation[]>(`/analysis/${id}/architecture`);
    return res.data;
  },

  simulateScalability: async (id: string): Promise<ScalabilitySimulation> => {
    const res = await apiClient.post<ScalabilitySimulation>(`/analysis/${id}/simulate-scalability`);
    return res.data;
  },

  // ML Training & Status
  getMLStatus: async (): Promise<MLStatus> => {
    const res = await apiClient.get<MLStatus>('/ml/status');
    return res.data;
  },

  trainML: async (modelType: string = 'random_forest') => {
    const res = await apiClient.post('/ml/train', { model_type: modelType });
    return res.data;
  },

  // Report URLs
  getPdfReportUrl: (id: string) => `/api/analysis/${id}/report/pdf`,
  getJsonReportUrl: (id: string) => `/api/analysis/${id}/report/json`,
};

export default api;
