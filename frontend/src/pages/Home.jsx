import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch, getUser, clearAuth } from "../api";

const PRESETS = [
  {
    label: "Clear Schema",
    database_context: "Table users(id, name, age, city)",
    question: "Show all users older than 25",
  },
  {
    label: "Missing Column",
    database_context: "Table users(id, name)",
    question: "Show all users older than 25",
  },
  {
    label: "Ambiguous Question",
    database_context: "Table users(id, name, age, city)",
    question: "Show recent users",
  },
];

export default function Home() {
  const navigate = useNavigate();
  const user = getUser();

  const [databaseContext, setDatabaseContext] = useState(
    PRESETS[0].database_context,
  );
  const [question, setQuestion] = useState(PRESETS[0].question);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);
  const [execResult, setExecResult] = useState(null);
  const [execLoading, setExecLoading] = useState(false);

  const handleLogout = () => {
    clearAuth();
    navigate("/login");
  };

  const handleGenerate = async () => {
    if (!databaseContext.trim() || !question.trim()) {
      setError("Please provide both the database context and a question.");
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);
    setExecResult(null);
    setCopied(false);

    try {
      const data = await apiFetch("/generate", {
        method: "POST",
        body: JSON.stringify({
          database_context: databaseContext,
          question: question,
        }),
      });
      setResult(data);
    } catch (e) {
      if (
        e.message.toLowerCase().includes("credentials") ||
        e.message.includes("401")
      ) {
        clearAuth();
        navigate("/login");
      } else {
        setError(e.message || "Something went wrong while generating SQL.");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleCopySql = () => {
    if (!result?.sql_query) return;
    navigator.clipboard.writeText(result.sql_query);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const handleExecute = async () => {
    if (!result?.sql_query) return;
    setExecLoading(true);
    setExecResult(null);
    try {
      const data = await apiFetch("/execute", {
        method: "POST",
        body: JSON.stringify({
          database_context: databaseContext,
          sql_query: result.sql_query,
        }),
      });
      setExecResult(data);
    } catch (e) {
      setExecResult({ success: false, error: e.message });
    } finally {
      setExecLoading(false);
    }
  };

  const applyPreset = (preset) => {
    setDatabaseContext(preset.database_context);
    setQuestion(preset.question);
    setResult(null);
    setExecResult(null);
    setError("");
  };

  return (
    <div className="app-container">
      <header className="header">
        <div className="brand">
          <img
            src="/Text2SQL_logo.png"
            alt="text2sql logo"
            className="brand-logo"
          />
          <div>
            <h1>Text2SQL Studio</h1>
            <p>Schema-grounded Natural Language to SQL Generator</p>
          </div>
        </div>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: "0.6rem",
            flexWrap: "wrap",
          }}
        >
          <span className="badge">{user?.email || "User"}</span>
          <Link
            to="/history"
            className="preset-btn"
            style={{ textDecoration: "none" }}
          >
            History
          </Link>
          <button type="button" className="preset-btn" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </header>

      <main className="card">
        <div className="presets">
          <span className="presets-label">Try Examples:</span>
          {PRESETS.map((preset) => (
            <button
              key={preset.label}
              type="button"
              className="preset-btn"
              onClick={() => applyPreset(preset)}
            >
              {preset.label}
            </button>
          ))}
        </div>

        <div className="form-grid">
          <div className="field">
            <label>
              <span>Database Context</span>
              <span className="field-hint">
                Explicit tables &amp; columns only
              </span>
            </label>
            <textarea
              rows={3}
              value={databaseContext}
              onChange={(e) => setDatabaseContext(e.target.value)}
              placeholder="Table users(id, name, age, city)"
            />
          </div>
          <div className="field">
            <label>
              <span>Natural Language Question</span>
              <span className="field-hint">What do you want to query?</span>
            </label>
            <textarea
              rows={2}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Show all users older than 25"
            />
          </div>
        </div>

        <div className="actions">
          <button
            type="button"
            className="btn-primary"
            onClick={handleGenerate}
            disabled={loading}
          >
            {loading ? "Generating SQL..." : "Generate SQL"}
          </button>
        </div>

        {error && <div className="alert-error">{error}</div>}
      </main>

      {loading && (
        <div className="loader-overlay" role="status" aria-live="polite">
          <div className="loader-box">
            <div className="spinner" />
            <span className="loader-text">Generating SQL...</span>
          </div>
        </div>
      )}

      {result && (
        <section className="result-card">
          <div>
            <div className="section-header">
              <span className="section-title">Generated SQL Query</span>
              <button
                type="button"
                className="copy-btn"
                onClick={handleCopySql}
              >
                {copied ? "Copied!" : "Copy SQL"}
              </button>
            </div>
            <pre className="sql-block">{result.sql_query}</pre>
          </div>

          <div style={{ marginTop: "0.25rem" }}>
            <button
              type="button"
              className="btn-primary"
              onClick={handleExecute}
              disabled={execLoading}
            >
              {execLoading ? "Running Query..." : "Run Query"}
            </button>

            {execResult && (
              <div style={{ marginTop: "1rem" }}>
                {execResult.success ? (
                  execResult.rows.length > 0 ? (
                    <div style={{ overflowX: "auto" }}>
                      <table
                        style={{
                          width: "100%",
                          borderCollapse: "collapse",
                          fontSize: "0.85rem",
                        }}
                      >
                        <thead>
                          <tr>
                            {execResult.columns.map((col) => (
                              <th
                                key={col}
                                style={{
                                  textAlign: "left",
                                  padding: "0.55rem 0.65rem",
                                  borderBottom:
                                    "1px solid var(--border-strong)",
                                  color: "#c7d2fe",
                                }}
                              >
                                {col}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody>
                          {execResult.rows.map((row, idx) => (
                            <tr key={idx}>
                              {execResult.columns.map((col) => (
                                <td
                                  key={col}
                                  style={{
                                    padding: "0.5rem 0.65rem",
                                    borderBottom: "1px solid var(--border)",
                                    color: "#e2e8f0",
                                  }}
                                >
                                  {String(row[col] ?? "")}
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  ) : (
                    <p className="field-hint">
                      Query executed successfully — 0 rows returned.
                    </p>
                  )
                ) : (
                  <div className="alert-error">
                    SQL Error: {execResult.error}
                  </div>
                )}
              </div>
            )}
          </div>

          <div>
            <div className="section-header">
              <span className="section-title">Explanation</span>
            </div>
            <p className="explanation-text">{result.explanation}</p>
          </div>

          <div className="meta-grid">
            <div className="meta-box">
              <div className="section-header">
                <span className="section-title">Tables Used</span>
              </div>
              <div className="pill-list">
                {result.tables_used?.length ? (
                  result.tables_used.map((table, idx) => (
                    <span key={idx} className="pill">
                      {table}
                    </span>
                  ))
                ) : (
                  <span className="field-hint">None</span>
                )}
              </div>
            </div>

            <div className="meta-box">
              <div className="section-header">
                <span className="section-title">Conditions Applied</span>
              </div>
              <div className="pill-list">
                {result.conditions_applied?.length ? (
                  result.conditions_applied.map((cond, idx) => {
                    const isUnclear = cond.toLowerCase().startsWith("unclear");
                    return (
                      <span
                        key={idx}
                        className={`pill ${isUnclear ? "pill-unclear" : ""}`}
                      >
                        {cond}
                      </span>
                    );
                  })
                ) : (
                  <span className="field-hint">None</span>
                )}
              </div>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
