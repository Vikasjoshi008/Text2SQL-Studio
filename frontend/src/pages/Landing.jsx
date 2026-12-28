import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";

export default function Landing() {
  const glowRef = useRef(null);

  useEffect(() => {
    // Skip cursor glow on touch devices or reduced motion preference
    const isTouch = window.matchMedia("(hover: none)").matches;
    const prefersReduced = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;
    if (isTouch || prefersReduced) return;

    let rafId = null;
    const handleMove = (e) => {
      if (rafId) return;
      rafId = requestAnimationFrame(() => {
        if (glowRef.current) {
          glowRef.current.style.transform = `translate3d(${e.clientX}px, ${e.clientY}px, 0)`;
        }
        rafId = null;
      });
    };

    window.addEventListener("pointermove", handleMove, { passive: true });
    return () => {
      window.removeEventListener("pointermove", handleMove);
      if (rafId) cancelAnimationFrame(rafId);
    };
  }, []);

  useEffect(() => {
    const els = document.querySelectorAll(".reveal");
    if (!els.length) return;

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -30px 0px" },
    );

    els.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, []);

  return (
    <div className="landing-page">
      {/* Desktop cursor glow */}
      <div ref={glowRef} className="cursor-glow" aria-hidden="true" />

      <nav className="landing-nav">
        <Link to="/" className="brand" style={{ textDecoration: "none" }}>
          <img src="/Text2SQL_logo.png" alt="logo" className="brand-logo" />
          <span className="brand-name">Text2SQL Studio</span>
        </Link>
        <div className="landing-nav-links">
          <Link to="/login" className="nav-link">
            Log in
          </Link>
          <Link to="/signup" className="btn-primary nav-cta">
            Get Started
          </Link>
        </div>
      </nav>

      <section className="hero reveal">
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
        <div className="feature-card reveal">
          <div className="feature-icon">🛡️</div>
          <h3>Schema-Grounded</h3>
          <p>
            Only uses tables and columns explicitly provided in your schema
            context. Zero hallucination.
          </p>
        </div>
        <div
          className="feature-card reveal"
          style={{ transitionDelay: "60ms" }}
        >
          <div className="feature-icon">🔍</div>
          <h3>Ambiguity Detection</h3>
          <p>
            Flags vague terms like &quot;recent&quot; or &quot;top&quot; and
            routes them to a safe clarification flow.
          </p>
        </div>
        <div
          className="feature-card reveal"
          style={{ transitionDelay: "120ms" }}
        >
          <div className="feature-icon">⚡</div>
          <h3>Live SQL Preview</h3>
          <p>
            Runs generated SQL inside an isolated in-memory SQLite sandbox and
            shows instant results.
          </p>
        </div>
        <div
          className="feature-card reveal"
          style={{ transitionDelay: "180ms" }}
        >
          <div className="feature-icon">🎫</div>
          <h3>Action Tickets</h3>
          <p>
            Every query produces a structured ticket with priority, handler, and
            human-review status.
          </p>
        </div>
      </section>

      <footer className="landing-footer reveal">
        <p>
          Built for Innomatics Research Labs · LLM Application Engineer
          Internship
        </p>
      </footer>
    </div>
  );
}
