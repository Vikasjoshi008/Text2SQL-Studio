import { Link } from "react-router-dom";

export default function Landing() {
  return (
    <div className="landing-page">
      <nav className="landing-nav">
        <div className="brand">
          <img src="/Text2SQL_logo.png" alt="logo" className="brand-logo" />
          <span className="brand-name">Text2SQL Studio</span>
        </div>
        <div className="landing-nav-links">
          <Link to="/login" className="nav-link">
            Log in
          </Link>
          <Link to="/signup" className="btn-primary nav-cta">
            Get Started
          </Link>
        </div>
      </nav>

      <section className="hero">
        <span className="badge">Powered by LangChain + Groq</span>
        <h1>
          Turn Natural Language into{" "}
          <span className="gradient-text">Production SQL</span>
        </h1>
        <p className="hero-sub">
          Schema-grounded SQL generation with ambiguity detection, safe
          fallbacks, and instant in-memory query previews. No hallucinated
          columns.
        </p>
        <div className="hero-actions">
          <Link to="/signup" className="btn-primary">
            Start Generating Free
          </Link>
          <Link to="/login" className="btn-secondary">
            Sign In
          </Link>
        </div>
      </section>

      <section className="features">
        <div className="feature-card">
          <h3>Schema-Grounded</h3>
          <p>
            Only uses tables and columns explicitly provided in your schema
            context. Zero hallucination.
          </p>
        </div>
        <div className="feature-card">
          <h3>Ambiguity Detection</h3>
          <p>
            Flags vague terms like "recent" or "top" and routes them to a safe
            clarification flow.
          </p>
        </div>
        <div className="feature-card">
          <h3>Live SQL Preview</h3>
          <p>
            Runs generated SQL inside an isolated in-memory SQLite sandbox and
            shows instant results.
          </p>
        </div>
        <div className="feature-card">
          <h3>Action Tickets</h3>
          <p>
            Every query produces a structured ticket with priority, handler, and
            human-review status.
          </p>
        </div>
      </section>

      <footer className="landing-footer">
        <p>
          Built for Innomatics Research Labs · LLM Application Engineer
          Internship
        </p>
      </footer>
    </div>
  );
}
