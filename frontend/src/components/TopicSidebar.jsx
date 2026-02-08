import { useState, useRef, useEffect } from 'react';
import { useTopics, useDeleteTopic, useRenameTopic } from '../hooks/useNotes';

export default function TopicSidebar({ selectedTopic, onTopicSelect }) {
  const { data: topics, isLoading, error } = useTopics();
  const deleteTopicMutation = useDeleteTopic();
  const renameTopicMutation = useRenameTopic();
  const [confirmDelete, setConfirmDelete] = useState(null);
  const [editingSlug, setEditingSlug] = useState(null);
  const [editValue, setEditValue] = useState('');
  const editInputRef = useRef(null);

  useEffect(() => {
    if (editingSlug && editInputRef.current) {
      editInputRef.current.focus();
      editInputRef.current.select();
    }
  }, [editingSlug]);

  const handleRenameClick = (e, topic) => {
    e.stopPropagation();
    setEditingSlug(topic.slug);
    setEditValue(topic.name);
  };

  const handleRenameSubmit = async (slug) => {
    const trimmed = editValue.trim();
    if (!trimmed) {
      setEditingSlug(null);
      return;
    }
    try {
      const result = await renameTopicMutation.mutateAsync({ slug, name: trimmed });
      if (selectedTopic === slug && result.slug !== slug) {
        onTopicSelect(result.slug);
      }
    } catch (err) {
      const detail = err?.response?.data?.detail;
      alert(detail || 'Failed to rename topic');
    }
    setEditingSlug(null);
  };

  const handleRenameKeyDown = (e, slug) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleRenameSubmit(slug);
    } else if (e.key === 'Escape') {
      setEditingSlug(null);
    }
  };

  const handleDeleteClick = (e, topicSlug, topicName, noteCount) => {
    e.stopPropagation();
    // First confirm
    if (window.confirm(`Delete the topic "${topicName}" and all ${noteCount} note(s) inside it?`)) {
      // Second confirm
      setConfirmDelete({ slug: topicSlug, name: topicName, noteCount });
    }
  };

  const handleConfirmDelete = async () => {
    const { slug } = confirmDelete;
    setConfirmDelete(null);
    if (selectedTopic === slug) {
      onTopicSelect(null);
    }
    await deleteTopicMutation.mutateAsync(slug);
  };

  if (isLoading) {
    return (
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
        <h3 className="text-lg font-bold mb-4 text-gray-900 dark:text-white">Topics</h3>
        <p className="text-gray-500 dark:text-gray-400">Loading...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
        <h3 className="text-lg font-bold mb-4 text-gray-900 dark:text-white">Topics</h3>
        <p className="text-red-500">Error loading topics</p>
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-4">
      <h3 className="text-lg font-bold mb-4 text-gray-900 dark:text-white">Topics</h3>

      <button
        onClick={() => onTopicSelect(null)}
        className={`w-full text-left px-3 py-2 rounded-md mb-1 ${
          selectedTopic === null
            ? 'bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 font-medium'
            : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
        }`}
      >
        All Notes
      </button>

      <div className="space-y-1">
        {topics && topics.map((topic) => (
          <div key={topic.slug} className="group relative flex items-center">
            {editingSlug === topic.slug ? (
              <div className="w-full flex items-center px-2 py-1">
                <input
                  ref={editInputRef}
                  type="text"
                  value={editValue}
                  onChange={(e) => setEditValue(e.target.value)}
                  onKeyDown={(e) => handleRenameKeyDown(e, topic.slug)}
                  onBlur={() => handleRenameSubmit(topic.slug)}
                  disabled={renameTopicMutation.isPending}
                  className="w-full px-2 py-1 text-sm rounded border border-blue-400 dark:border-blue-600 bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
              </div>
            ) : (
              <>
                <button
                  onClick={() => onTopicSelect(topic.slug)}
                  className={`w-full text-left px-3 py-2 rounded-md flex justify-between items-center ${
                    selectedTopic === topic.slug
                      ? 'bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 font-medium'
                      : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                  }`}
                >
                  <span className="truncate pr-2">{topic.name}</span>
                  <span className="text-xs text-gray-500 dark:text-gray-400 flex-shrink-0">{topic.note_count}</span>
                </button>
                <button
                  onClick={(e) => handleRenameClick(e, topic)}
                  disabled={renameTopicMutation.isPending}
                  className="absolute right-7 mr-1 p-1 rounded opacity-0 group-hover:opacity-100 transition-opacity text-gray-400 hover:text-blue-500 dark:text-gray-500 dark:hover:text-blue-400"
                  title={`Rename topic "${topic.name}"`}
                >
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" />
                  </svg>
                </button>
                <button
                  onClick={(e) => handleDeleteClick(e, topic.slug, topic.name, topic.note_count)}
                  disabled={deleteTopicMutation.isPending}
                  className="absolute right-0 mr-1 p-1 rounded opacity-0 group-hover:opacity-100 transition-opacity text-gray-400 hover:text-red-500 dark:text-gray-500 dark:hover:text-red-400"
                  title={`Delete topic "${topic.name}"`}
                >
                  <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </button>
              </>
            )}
          </div>
        ))}
      </div>

      {(!topics || topics.length === 0) && (
        <p className="text-gray-500 dark:text-gray-400 text-sm mt-2">No topics yet</p>
      )}

      {/* Second confirmation modal */}
      {confirmDelete && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl p-6 mx-4 max-w-sm w-full">
            <h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
              Are you sure?
            </h4>
            <p className="text-gray-600 dark:text-gray-300 mb-4">
              This will permanently delete the topic <strong>"{confirmDelete.name}"</strong> and
              all <strong>{confirmDelete.noteCount}</strong> note(s) inside it. This action cannot be undone.
            </p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setConfirmDelete(null)}
                className="px-4 py-2 rounded-md text-gray-700 dark:text-gray-300 bg-gray-100 dark:bg-gray-700 hover:bg-gray-200 dark:hover:bg-gray-600"
              >
                Cancel
              </button>
              <button
                onClick={handleConfirmDelete}
                className="px-4 py-2 rounded-md bg-red-600 text-white hover:bg-red-700"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
