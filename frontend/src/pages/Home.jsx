import { useState } from 'react';
import ArticleInput from '../components/ArticleInput';
import NoteCard from '../components/NoteCard';
import TopicSidebar from '../components/TopicSidebar';
import SearchBar from '../components/SearchBar';
import ThemeToggle from '../components/ThemeToggle';
import { useNotes, useSearch } from '../hooks/useNotes';

export default function Home() {
  const [selectedTopic, setSelectedTopic] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');

  const handleTopicSelect = (topic) => {
    setSearchQuery('');
    setSelectedTopic(topic);
  };

  const { data: notes, isLoading: notesLoading, error: notesError } = useNotes(
    selectedTopic ? { topic: selectedTopic } : {}
  );

  const { data: searchResults, isLoading: searchLoading, error: searchError } = useSearch(searchQuery);

  const displayNotes = searchQuery ? searchResults : notes;
  const isLoading = searchQuery ? searchLoading : notesLoading;

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <div className="container mx-auto px-4 py-8">
        <header className="mb-8 flex justify-between items-start">
          <div>
            <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">Note Taking App</h1>
            <p className="text-gray-600 dark:text-gray-400">AI-powered note extraction from articles</p>
          </div>
          <ThemeToggle />
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Sidebar */}
          <aside className="lg:col-span-1">
            <TopicSidebar
              selectedTopic={selectedTopic}
              onTopicSelect={handleTopicSelect}
            />
          </aside>

          {/* Main Content */}
          <main className="lg:col-span-3">
            <ArticleInput />

            <SearchBar onSearch={setSearchQuery} searchQuery={searchQuery} />

            {searchQuery && (
              <div className="mb-4 p-3 bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 rounded-md">
                Searching for: "{searchQuery}"
              </div>
            )}

            {selectedTopic && !searchQuery && (
              <div className="mb-4 p-3 bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 rounded-md flex justify-between items-center">
                <span>Filtered by topic: {selectedTopic}</span>
                <button
                  onClick={() => setSelectedTopic(null)}
                  className="text-sm underline hover:no-underline"
                >
                  Clear filter
                </button>
              </div>
            )}

            {isLoading && (
              <div className="text-center py-8 text-gray-500 dark:text-gray-400">
                Loading notes...
              </div>
            )}

            {notesError && !searchQuery && (
              <div className="text-center py-8 text-red-500">
                Error loading notes: {notesError.message}
              </div>
            )}

            {searchError && searchQuery && (
              <div className="text-center py-8 text-red-500">
                Search failed: {searchError.message}
              </div>
            )}

            {!isLoading && displayNotes && displayNotes.length === 0 && (
              <div className="text-center py-8 text-gray-500 dark:text-gray-400">
                {searchQuery
                  ? 'No notes found for your search.'
                  : 'No notes yet. Add an article to get started!'}
              </div>
            )}

            {!isLoading && displayNotes && displayNotes.length > 0 && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {displayNotes.map((note) => (
                  <NoteCard
                    key={note.note_id || note.id}
                    note={{
                      ...note,
                      id: note.note_id || note.id
                    }}
                  />
                ))}
              </div>
            )}
          </main>
        </div>
      </div>
    </div>
  );
}
