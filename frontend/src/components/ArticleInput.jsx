import { useState } from 'react';
import { useSubmitArticleFromURL, useSubmitArticleFromText } from '../hooks/useNotes';

export default function ArticleInput() {
  const [inputMode, setInputMode] = useState('url'); // 'url' or 'text'
  const [url, setUrl] = useState('');
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');

  const submitURL = useSubmitArticleFromURL();
  const submitText = useSubmitArticleFromText();

  const handleSubmit = (e) => {
    e.preventDefault();

    if (inputMode === 'url') {
      if (!url.trim()) return;
      submitURL.mutate(url);
      setUrl('');
    } else {
      if (!title.trim() || !content.trim()) return;
      submitText.mutate({ title, content });
      setTitle('');
      setContent('');
    }
  };

  const isLoading = submitURL.isPending || submitText.isPending;
  const error = submitURL.error || submitText.error;
  const isSuccess = submitURL.isSuccess || submitText.isSuccess;

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 mb-6">
      <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">Add New Article</h2>

      <div className="flex gap-4 mb-4">
        <button
          type="button"
          onClick={() => setInputMode('url')}
          className={`px-4 py-2 rounded-md ${
            inputMode === 'url'
              ? 'bg-blue-600 text-white'
              : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-gray-600'
          }`}
        >
          From URL
        </button>
        <button
          type="button"
          onClick={() => setInputMode('text')}
          className={`px-4 py-2 rounded-md ${
            inputMode === 'text'
              ? 'bg-blue-600 text-white'
              : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-gray-600'
          }`}
        >
          From Text
        </button>
      </div>

      <form onSubmit={handleSubmit}>
        {inputMode === 'url' ? (
          <div>
            <label htmlFor="url" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Article, YouTube, or Twitter URL
            </label>
            <input
              type="url"
              id="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://example.com/article, https://youtube.com/watch?v=..., or https://x.com/user/status/..."
              className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-400 dark:placeholder-gray-500"
              required
              disabled={isLoading}
            />
            <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
              Supports articles, YouTube videos, and Twitter/X posts
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            <div>
              <label htmlFor="title" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Title
              </label>
              <input
                type="text"
                id="title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Article title"
                className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-400 dark:placeholder-gray-500"
                required
                disabled={isLoading}
              />
            </div>
            <div>
              <label htmlFor="content" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Content
              </label>
              <textarea
                id="content"
                value={content}
                onChange={(e) => setContent(e.target.value)}
                placeholder="Paste article content here..."
                rows={8}
                className="w-full px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white dark:bg-gray-700 text-gray-900 dark:text-white placeholder-gray-400 dark:placeholder-gray-500"
                required
                disabled={isLoading}
              />
            </div>
          </div>
        )}

        <button
          type="submit"
          disabled={isLoading}
          className="mt-4 w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
        >
          {isLoading ? 'Processing...' : 'Extract Notes'}
        </button>
      </form>

      {isLoading && (
        <div className="mt-4 p-4 bg-blue-50 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 rounded-md">
          Processing article with AI... This may take a minute.
        </div>
      )}

      {error && (
        <div className="mt-4 p-4 bg-red-50 dark:bg-red-900/30 text-red-700 dark:text-red-300 rounded-md">
          Error: {error.response?.data?.detail || error.message}
        </div>
      )}

      {isSuccess && (
        <div className="mt-4 p-4 bg-green-50 dark:bg-green-900/30 text-green-700 dark:text-green-300 rounded-md">
          Note created successfully!
        </div>
      )}
    </div>
  );
}
