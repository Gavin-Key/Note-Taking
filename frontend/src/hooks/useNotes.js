import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  getNotes,
  getNote,
  updateNote,
  deleteNote,
  getFullArticle,
  submitArticleFromURL,
  submitArticleFromText,
  searchNotes,
  getSimilarNotes,
  getTopics,
  getNotesByTopic,
  renameTopic,
  deleteTopic,
  retakeNote,
} from '../services/api';

// Query keys
export const QUERY_KEYS = {
  NOTES: 'notes',
  NOTE: 'note',
  TOPICS: 'topics',
  SEARCH: 'search',
  SIMILAR: 'similar',
  FULL_ARTICLE: 'full-article',
};

// Notes hooks
export const useNotes = (filters = {}) => {
  return useQuery({
    queryKey: [QUERY_KEYS.NOTES, filters],
    queryFn: () => getNotes(filters),
  });
};

export const useNote = (noteId) => {
  return useQuery({
    queryKey: [QUERY_KEYS.NOTE, noteId],
    queryFn: () => getNote(noteId),
    enabled: !!noteId,
  });
};

export const useFullArticle = (noteId) => {
  return useQuery({
    queryKey: [QUERY_KEYS.FULL_ARTICLE, noteId],
    queryFn: () => getFullArticle(noteId),
    enabled: !!noteId,
  });
};

// Topics hooks
export const useTopics = () => {
  return useQuery({
    queryKey: [QUERY_KEYS.TOPICS],
    queryFn: getTopics,
  });
};

export const useNotesByTopic = (topicSlug) => {
  return useQuery({
    queryKey: [QUERY_KEYS.NOTES, { topic: topicSlug }],
    queryFn: () => getNotesByTopic(topicSlug),
    enabled: !!topicSlug,
  });
};

// Search hooks
export const useSearch = (query, topic = null, limit = 10) => {
  return useQuery({
    queryKey: [QUERY_KEYS.SEARCH, query, topic, limit],
    queryFn: () => searchNotes(query, topic, limit),
    enabled: !!query && query.length > 0,
  });
};

export const useSimilarNotes = (noteId, limit = 5) => {
  return useQuery({
    queryKey: [QUERY_KEYS.SIMILAR, noteId, limit],
    queryFn: () => getSimilarNotes(noteId, limit),
    enabled: !!noteId,
  });
};

// Mutation hooks
export const useSubmitArticleFromURL = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: submitArticleFromURL,
    onSuccess: () => {
      // Invalidate notes and topics queries to refresh the lists
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTES] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.TOPICS] });
    },
  });
};

export const useSubmitArticleFromText = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ title, content }) => submitArticleFromText(title, content),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTES] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.TOPICS] });
    },
  });
};

export const useUpdateNote = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ noteId, updates }) => updateNote(noteId, updates),
    onSuccess: (data, variables) => {
      // Invalidate specific note and notes list
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTE, variables.noteId] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTES] });
    },
  });
};

export const useRetakeNote = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: retakeNote,
    onSuccess: (data, noteId) => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTE, noteId] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTES] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.TOPICS] });
    },
  });
};

export const useRenameTopic = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ slug, name }) => renameTopic(slug, name),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTES] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.TOPICS] });
    },
  });
};

export const useDeleteTopic = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: deleteTopic,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTES] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.TOPICS] });
    },
  });
};

export const useDeleteNote = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: deleteNote,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.NOTES] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.TOPICS] });
    },
  });
};
