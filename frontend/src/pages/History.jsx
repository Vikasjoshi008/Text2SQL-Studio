import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch, clearAuth, getUser, getToken } from "../api";

export default function History() {
  const navigate = useNavigate();
  const user = getUser();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!getToken()) {
      navigate("/login");
      return;
    }
    const fetchHistory = async () => {
      try {
        const rows = await apiFetch("/history");
        setHistory(rows);
      } catch (e) {
        if (
          e.message.toLowerCase().includes("credentials") ||
          e.message.includes("401")
        ) {
          clearAuth();
          navigate("/login");
        } else {
          setError(e.message || "Failed to load history.");
        }
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, [navigate]);

  const handleLogout = () => {
    clearAuth();
    navigate("/login");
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
            <p>Query History</p>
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
            to="/app"
            className="preset-btn"
            style={{ textDecoration: "none" }}
          >
            Back to Generator
          </Link>
          <button type="button" className="preset-btn" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </header>

      <main className="result-card">
        <div className="section-header">
          <span className="section-title">
            Saved Queries ({history.length})
          </span>
        </div>

        {loading && (
          <div className="loader-box" style={{ margin: "1rem auto" }}>
            <div className="spinner" />
            <span className="loader-text">Loading history...</span>
          </div>
        )}

        {error && <div className="alert-error">{error}</div>}

        {!loading && !error && history.length === 0 && (
          <p className="field-hint" style={{ padding: "1rem 0" }}>
            No queries generated yet.{" "}
            <Link to="/app" style={{ color: "#a5b4fc" }}>
              Generate your first SQL query
            </Link>
          </p>
        )}

        {!loading && history.length > 0 && (
          <div
            style={{ display: "flex", flexDirection: "column", gap: "1rem" }}
          >
            {history.map((item) => (
              <div
                key={item.id}
                className="meta-box"
                style={{ textAlign: "left" }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    gap: "0.5rem",
                    flexWrap: "wrap",
                    marginBottom: "0.5rem",
                  }}
                >
                  <span className="field-hint">
                    {item.created_at
                      ? new Date(item.created_at).toLocaleString()
                      : ""}
                  </span>
                  {item.ticket?.priority && (
                    <span
                      className={`pill ${
                        item.ticket.priority === "READY_TO_EXECUTE"
                          ? ""
                          : "pill-unclear"
                      }`}
                    >
                      {item.ticket.priority}
                    </span>
                  )}
                </div>

                <p style={{ fontWeight: 600, marginBottom: "0.4rem" }}>
                  Q: {item.question}
                </p>
                <p
                  className="field-hint"
                  style={{
                    marginBottom: "0.5rem",
                    fontFamily: "var(--font-mono)",
                  }}
                >
                  Schema: {item.database_context}
                </p>

                <pre
                  className="sql-block"
                  style={{ fontSize: "0.82rem", marginBottom: "0.5rem" }}
                >
                  {item.sql_query}
                </pre>

                <p className="explanation-text" style={{ fontSize: "0.85rem" }}>
                  {item.explanation}
                </p>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
