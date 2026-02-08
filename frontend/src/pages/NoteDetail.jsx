import { useParams, useNavigate, Link } from 'react-router-dom';
import { useState, useRef } from 'react';
import {
  useNote,
  useFullArticle,
  useSimilarNotes,
  useDeleteNote,
  useUpdateNote,
  useRetakeNote,
} from '../hooks/useNotes';
import ThemeToggle from '../components/ThemeToggle';

export default function NoteDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [showFullArticle, setShowFullArticle] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [editedContent, setEditedContent] = useState({});

  const { data: note, isLoading, error } = useNote(id);
  const { data: fullArticle } = useFullArticle(id);
  const { data: similarNotes } = useSimilarNotes(id);
  const deleteNote = useDeleteNote();
  const updateNote = useUpdateNote();
  const retakeNote = useRetakeNote();
  const [isAddingTag, setIsAddingTag] = useState(false);
  const [newTag, setNewTag] = useState('');
  const tagInputRef = useRef(null);

  const handleRemoveTag = async (tagToRemove) => {
    const updatedTopics = note.topics.filter((t) => t !== tagToRemove);
    await updateNote.mutateAsync({
      noteId: id,
      updates: { topics: updatedTopics },
    });
  };

  const handleAddTag = async () => {
    const trimmed = newTag.trim();
    if (!trimmed || note.topics.includes(trimmed)) {
      setNewTag('');
      setIsAddingTag(false);
      return;
    }
    await updateNote.mutateAsync({
      noteId: id,
      updates: { topics: [...note.topics, trimmed] },
    });
    setNewTag('');
    setIsAddingTag(false);
  };

  const handleTagKeyDown = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleAddTag();
    } else if (e.key === 'Escape') {
      setNewTag('');
      setIsAddingTag(false);
    }
  };

  const handleDelete = async () => {
    if (window.confirm('Are you sure you want to delete this note?')) {
      await deleteNote.mutateAsync(id);
      navigate('/');
    }
  };

  const handleEdit = () => {
    setEditedContent({
      title: note.title,
      summary: note.summary,
      detailed_notes: note.detailed_notes,
    });
    setIsEditing(true);
  };

  const handleSave = async () => {
    await updateNote.mutateAsync({
      noteId: id,
      updates: editedContent,
    });
    setIsEditing(false);
  };

  const handleEditKeyDown = (e) => {
    if (e.key === 'Enter' && e.shiftKey) {
      e.preventDefault();
      handleSave();
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="text-gray-500 dark:text-gray-400">Loading note...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="text-red-500">Error loading note: {error.message}</div>
      </div>
    );
  }

  if (!note) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900 flex items-center justify-center">
        <div className="text-gray-500 dark:text-gray-400">Note not found</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <div className="container mx-auto px-4 py-8 max-w-4xl">
        <div className="flex justify-between items-center mb-6">
          <Link to="/" className="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300">
            &larr; Back to Notes
          </Link>
          <ThemeToggle />
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-8 mb-6">
          {isEditing ? (
            <div className="space-y-4">
              <input
                type="text"
                value={editedContent.title}
                onChange={(e) => setEditedContent({ ...editedContent, title: e.target.value })}
                onKeyDown={handleEditKeyDown}
                className="w-full text-3xl font-bold border-b-2 border-gray-200 dark:border-gray-600 focus:border-blue-500 outline-none pb-2 bg-transparent text-gray-900 dark:text-white"
              />
            </div>
          ) : (
            <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-4">{note.title}</h1>
          )}

          <div className="flex flex-wrap gap-2 mb-4 items-center">
            {note.topics.map((topic) => (
              <span
                key={topic}
                className="group relative px-3 py-1 bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 rounded-full text-sm inline-flex items-center"
              >
                {topic}
                <button
                  onClick={() => handleRemoveTag(topic)}
                  className="ml-1.5 hidden group-hover:inline-flex items-center justify-center w-4 h-4 rounded-full bg-blue-200 dark:bg-blue-800 hover:bg-red-400 hover:text-white text-blue-700 dark:text-blue-300 text-xs leading-none"
                  title={`Remove "${topic}"`}
                >
                  &times;
                </button>
              </span>
            ))}
            {isAddingTag ? (
              <input
                ref={tagInputRef}
                type="text"
                value={newTag}
                onChange={(e) => setNewTag(e.target.value)}
                onKeyDown={handleTagKeyDown}
                onBlur={handleAddTag}
                autoFocus
                placeholder="Tag name"
                className="px-3 py-1 border border-blue-300 dark:border-blue-600 rounded-full text-sm outline-none focus:ring-2 focus:ring-blue-400 w-32 bg-transparent text-gray-900 dark:text-white"
              />
            ) : (
              <button
                onClick={() => setIsAddingTag(true)}
                className="px-3 py-1 border border-dashed border-blue-300 dark:border-blue-600 text-blue-500 dark:text-blue-400 rounded-full text-sm hover:bg-blue-50 dark:hover:bg-blue-900/30"
              >
                + Add Tag
              </button>
            )}
          </div>

          <div className="text-sm text-gray-500 dark:text-gray-400 mb-6 space-y-1">
            {note.author && (
              <div className="text-base text-gray-700 dark:text-gray-300 font-medium">
                By {note.author}
              </div>
            )}
            <div>Created: {formatDate(note.created_at)}</div>
            <div>Updated: {formatDate(note.updated_at)}</div>
            {note.source_url && (
              <div>
                Source:{' '}
                <a
                  href={note.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300"
                >
                  {note.source_url}
                </a>
              </div>
            )}
          </div>

          <div className="prose dark:prose-invert max-w-none">
            {isEditing ? (
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Summary
                  </label>
                  <textarea
                    value={editedContent.summary}
                    onChange={(e) =>
                      setEditedContent({ ...editedContent, summary: e.target.value })
                    }
                    onKeyDown={handleEditKeyDown}
                    rows={3}
                    className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Detailed Notes
                  </label>
                  <textarea
                    value={editedContent.detailed_notes}
                    onChange={(e) =>
                      setEditedContent({ ...editedContent, detailed_notes: e.target.value })
                    }
                    onKeyDown={handleEditKeyDown}
                    rows={10}
                    className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                  />
                </div>
              </div>
            ) : (
              <>
                <h2 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">Summary</h2>
                <p className="mb-6 text-gray-700 dark:text-gray-300">{note.summary}</p>

                <h2 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">Key Points & Notable Quotes</h2>
                <ul className="list-disc list-inside mb-6 text-gray-700 dark:text-gray-300">
                  {note.key_points.map((point, index) => (
                    <li key={index}>{point}</li>
                  ))}
                </ul>

                <h2 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">Notes</h2>
                <div className="whitespace-pre-wrap text-gray-700 dark:text-gray-300">{note.detailed_notes}</div>
              </>
            )}
          </div>

          <div className="mt-8 flex gap-3">
            {isEditing ? (
              <>
                <button
                  onClick={handleSave}
                  disabled={updateNote.isPending}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400"
                >
                  {updateNote.isPending ? 'Saving...' : 'Save'}
                </button>
                <button
                  onClick={() => setIsEditing(false)}
                  className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-md hover:bg-gray-300 dark:hover:bg-gray-600"
                >
                  Cancel
                </button>
              </>
            ) : (
              <>
                <button
                  onClick={handleEdit}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
                >
                  Edit
                </button>
                {fullArticle && (
                  <>
                    <button
                      onClick={() => setShowFullArticle(!showFullArticle)}
                      className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-md hover:bg-gray-300 dark:hover:bg-gray-600"
                    >
                      {showFullArticle ? 'Hide' : 'Show'} Full Article
                    </button>
                    <button
                      onClick={() => retakeNote.mutate(id)}
                      disabled={retakeNote.isPending}
                      className="px-4 py-2 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-md hover:bg-gray-300 dark:hover:bg-gray-600 disabled:bg-gray-400 disabled:text-gray-500"
                    >
                      {retakeNote.isPending ? 'Retaking...' : 'Retake Notes'}
                    </button>
                  </>
                )}
                <button
                  onClick={handleDelete}
                  disabled={deleteNote.isPending}
                  className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:bg-gray-400"
                >
                  {deleteNote.isPending ? 'Deleting...' : 'Delete'}
                </button>
              </>
            )}
          </div>
        </div>

        {showFullArticle && fullArticle && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-8 mb-6">
            <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">Full Article</h2>
            <div className="prose dark:prose-invert max-w-none whitespace-pre-wrap text-gray-700 dark:text-gray-300">
              {fullArticle.full_content}
            </div>
          </div>
        )}

        {similarNotes && similarNotes.length > 0 && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-8">
            <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">Similar Notes</h2>
            <div className="space-y-3">
              {similarNotes.map((similar) => (
                <Link
                  key={similar.note_id}
                  to={`/notes/${similar.note_id}`}
                  className="block p-4 border border-gray-200 dark:border-gray-600 rounded-md hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
                >
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h3 className="font-semibold text-gray-900 dark:text-white">{similar.title}</h3>
                      <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">{similar.summary}</p>
                      <div className="flex gap-2 mt-2">
                        {similar.topics.map((topic) => (
                          <span
                            key={topic}
                            className="px-2 py-1 bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 text-xs rounded-full"
                          >
                            {topic}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div className="text-sm text-gray-500 dark:text-gray-400 ml-4">
                      {Math.round(similar.relevance_score * 100)}% match
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
