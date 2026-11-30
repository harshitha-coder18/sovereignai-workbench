import { useState } from "react";

const API = "http://127.0.0.1:8001/api/v1/search/documents";

export default function KnowledgeSearchPage() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searched, setSearched] = useState(false);

  async function handleSearch(e) {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setError("");
    setResults([]);
    setSearched(true);

    try {
      const response = await fetch(API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: query.trim(),
          top_k: 5,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Search failed");
      }

      const items = Array.isArray(data)
        ? data
        : data.results || data.documents || data.matches || [];

      setResults(items);
    } catch (err) {
      setError(err.message || "Unable to search documents.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="knowledge-search-page">
      <div className="knowledge-search-header">
        <div className="knowledge-search-eyebrow">PRIVATE KNOWLEDGE BASE</div>
        <h1>Knowledge Search</h1>
        <p>Find relevant information across your uploaded documents.</p>
      </div>

      <form className="knowledge-search-form" onSubmit={handleSearch}>
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search your documents..."
          disabled={loading}
        />
        <button type="submit" disabled={loading || !query.trim()}>
          {loading ? "Searching..." : "Search"}
        </button>
      </form>

      <div className="knowledge-search-meta">
        <span>LOCAL DOCUMENT SEARCH</span>
        <span>TOP 5 RESULTS</span>
      </div>

      {loading && (
        <div className="knowledge-search-state">
          Searching your knowledge base...
        </div>
      )}

      {error && (
        <div className="knowledge-search-error">
          {error}
        </div>
      )}

      {!loading && searched && !error && results.length === 0 && (
        <div className="knowledge-search-state">
          No results found. Try different keywords.
        </div>
      )}

      {!searched && !loading && (
        <div className="knowledge-search-state">
          <div className="knowledge-search-empty-icon">⌕</div>
          <h3>Search your knowledge</h3>
          <p>Enter a query to find relevant content in your uploaded files.</p>
        </div>
      )}

      <div className="knowledge-search-results">
        {results.map((item, index) => (
          <div className="knowledge-search-result" key={item.id || index}>
            <div className="knowledge-search-result-top">
              <span className="knowledge-search-result-number">
                RESULT {String(index + 1).padStart(2, "0")}
              </span>
              {item.similarity_score != null && (
                <span className="knowledge-search-score">
                  Score: {Number(item.similarity_score).toFixed(3)}
                </span>
              )}
            </div>

            <h3>
              {item.filename || item.file_name || item.document_name ||
                item.source || "Document"}
            </h3>

            <p>
              {item.text || item.content || item.chunk || item.page_content ||
                item.snippet || JSON.stringify(item)}
            </p>

            {item.page != null && (
              <span className="knowledge-search-page-number">
                Page {item.page}
              </span>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

