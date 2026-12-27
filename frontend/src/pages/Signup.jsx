import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch, setAuth } from "../api";
import { GoogleLogin } from "@react-oauth/google";

export default function Signup() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await apiFetch("/auth/signup", {
        method: "POST",
        body: JSON.stringify({ email, password, full_name: fullName }),
      });
      setAuth(data.access_token, data.user);
      navigate("/app");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleSuccess = async (credentialResponse) => {
    setLoading(true);
    setError("");
    try {
      const data = await apiFetch("/auth/google", {
        method: "POST",
        body: JSON.stringify({ credential: credentialResponse.credential }),
      });
      setAuth(data.access_token, data.user);
      navigate("/app");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page-wrapper">
      <nav className="landing-nav auth-nav">
        <Link to="/" className="brand" style={{ textDecoration: "none" }}>
          <img src="/Text2SQL_logo.png" alt="logo" className="brand-logo" />
          <span className="brand-name">Text2SQL Studio</span>
        </Link>
        <div className="landing-nav-links">
          <Link to="/" className="nav-link">
            Home
          </Link>
          <Link to="/login" className="btn-primary nav-cta">
            Log In
          </Link>
        </div>
      </nav>

      <div className="auth-page">
        <div className="card auth-card">
          <div className="auth-header">
            <img
              src="/Text2SQL_logo.png"
              alt="logo"
              className="brand-logo"
              style={{ margin: "0 auto 0.75rem", width: 52, height: 52 }}
            />
            <h1>Create account</h1>
            <p>Start generating SQL with AI</p>
          </div>
          <form onSubmit={handleSubmit} className="auth-form">
            <div className="field">
              <label>Full Name</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Your name"
              />
            </div>
            <div className="field">
              <label>Email</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                placeholder="you@example.com"
              />
            </div>
            <div className="field">
              <label>Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={6}
                placeholder="At least 6 characters"
              />
            </div>
            {error && <div className="alert-error">{error}</div>}
            <button type="submit" className="btn-primary" disabled={loading}>
              {loading ? "Creating..." : "Sign Up"}
            </button>
          </form>

          <div style={{ marginTop: "1rem", textAlign: "center" }}>
            <GoogleLogin
              onSuccess={handleGoogleSuccess}
              onError={() => setError("Google login failed")}
              use_fedcm_for_button={true}
            />
          </div>
          <p className="auth-footer">
            Already have an account? <Link to="/login">Log in</Link>
          </p>
        </div>
      </div>

      {loading && (
        <div className="loader-overlay" role="status" aria-live="polite">
          <div className="loader-box">
            <div className="spinner" />
            <span className="loader-text">Creating account...</span>
          </div>
        </div>
      )}
    </div>
  );
}
