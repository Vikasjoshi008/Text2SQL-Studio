import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch, setAuth } from "../api";
import { GoogleLogin } from "@react-oauth/google";

export default function Login() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const data = await apiFetch("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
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
          <Link to="/signup" className="btn-primary nav-cta">
            Sign Up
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
            <h1>Welcome back</h1>
            <p>Sign in to Text2SQL Studio</p>
          </div>
          <form onSubmit={handleSubmit} className="auth-form">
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
                placeholder="••••••••"
              />
            </div>
            {error && <div className="alert-error">{error}</div>}
            <button type="submit" className="btn-primary" disabled={loading}>
              {loading ? "Signing in..." : "Sign In"}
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
            Don&apos;t have an account? <Link to="/signup">Sign up</Link>
          </p>
        </div>
      </div>

      {loading && (
        <div className="loader-overlay" role="status" aria-live="polite">
          <div className="loader-box">
            <div className="spinner" />
            <span className="loader-text">Signing in...</span>
          </div>
        </div>
      )}
    </div>
  );
}
