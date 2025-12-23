import axios from 'axios';
import { OptimizeRequest, OptimizeResponse, Resume } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:3001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const optimizeResume = async (data: OptimizeRequest): Promise<OptimizeResponse> => {
  const response = await api.post<OptimizeResponse>('/optimize', data);
  return response.data;
};

export const getResumes = async (): Promise<Resume[]> => {
  const response = await api.get<Resume[]>('/resumes');
  return response.data;
};

export const getResume = async (id: string): Promise<Resume> => {
  const response = await api.get<Resume>(`/resumes/${id}`);
  return response.data;
};

export const deleteResume = async (id: string): Promise<void> => {
  await api.delete(`/resumes/${id}`);
};

export default api;
