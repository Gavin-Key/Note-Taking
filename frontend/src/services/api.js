import axios from 'axios';

const API_BASE_URL = '/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 120000, // 2 minutes for LLM processing
});

// Articles API
export const submitArticleFromURL = async (url) => {
  const response = await apiClient.post('/articles/from-url', { url });
  return response.data;
};

export const submitArticleFromText = async (title, content) => {
  const response = await apiClient.post('/articles/from-text', { title, content });
  return response.data;
};

// Notes API
export const getNotes = async (params = {}) => {
  const response = await apiClient.get('/notes', { params });
  return response.data;
};

export const getNote = async (noteId) => {
  const response = await apiClient.get(`/notes/${noteId}`);
  return response.data;
};

export const updateNote = async (noteId, updates) => {
  const response = await apiClient.put(`/notes/${noteId}`, updates);
  return response.data;
};

export const deleteNote = async (noteId) => {
  await apiClient.delete(`/notes/${noteId}`);
};

export const getFullArticle = async (noteId) => {
  const response = await apiClient.get(`/notes/${noteId}/full-article`);
  return response.data;
};

export const retakeNote = async (noteId) => {
  const response = await apiClient.post(`/notes/${noteId}/retake`);
  return response.data;
};

// Search API
export const searchNotes = async (query, topic = null, limit = 10) => {
  const params = { q: query, limit };
  if (topic) params.topic = topic;
  const response = await apiClient.get('/search', { params });
  return response.data;
};

export const getSimilarNotes = async (noteId, limit = 5) => {
  const response = await apiClient.get(`/search/${noteId}/similar`, { params: { limit } });
  return response.data;
};

// Topics API
export const getTopics = async () => {
  const response = await apiClient.get('/topics');
  return response.data;
};

export const getNotesByTopic = async (topicSlug) => {
  const response = await apiClient.get(`/topics/${topicSlug}/notes`);
  return response.data;
};

export const renameTopic = async (topicSlug, newName) => {
  const response = await apiClient.put(`/topics/${topicSlug}`, { name: newName });
  return response.data;
};

export const deleteTopic = async (topicSlug) => {
  await apiClient.delete(`/topics/${topicSlug}`);
};

// Health check
export const healthCheck = async () => {
  const response = await apiClient.get('/health');
  return response.data;
};

export default apiClient;
