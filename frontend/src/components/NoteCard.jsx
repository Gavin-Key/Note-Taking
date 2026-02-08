import { Link } from 'react-router-dom';

export default function NoteCard({ note }) {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  };

  return (
    <Link
      to={`/notes/${note.id}`}
      className="block bg-white dark:bg-gray-800 rounded-lg shadow-md hover:shadow-lg transition-shadow p-5"
    >
      <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-2 line-clamp-2">
        {note.title}
      </h3>

      <p className="text-gray-600 dark:text-gray-400 mb-3 line-clamp-3">
        {note.summary}
      </p>

      <div className="flex flex-wrap gap-2 mb-3">
        {Array.isArray(note.topics) && note.topics.map((topic) => (
          <span
            key={topic}
            className="px-2 py-1 bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 text-xs rounded-full"
          >
            {topic}
          </span>
        ))}
      </div>

      <div className="flex justify-between items-center text-sm text-gray-500 dark:text-gray-400">
        <div>
          {note.author && <span className="block text-gray-700 dark:text-gray-300 font-medium">{note.author}</span>}
          {note.updated_at && <span>Updated: {formatDate(note.updated_at)}</span>}
        </div>
        {note.source_url && (
          <a
            href={note.source_url}
            target="_blank"
            rel="noopener noreferrer"
            onClick={(e) => e.stopPropagation()}
            className="text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-300 hover:underline"
          >
            Source
          </a>
        )}
      </div>
    </Link>
  );
}
