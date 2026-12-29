import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "./auth-context";
import { readApiError } from "./apiError";

const API_URL = "http://127.0.0.1:8000/api/auth/login";

function BrandMark() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M11 20A7 7 0 0 1 4 13c0-6 6-9 16-9 0 10-3 16-9 16Z" />
      <path d="M4 21c2-6 6-9 12-11" />
    </svg>
  );
}

export default function Login() {
  const [phoneOrEmail, setPhoneOrEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          phone_or_email: phoneOrEmail.trim(),
          password,
          full_name: fullName.trim(),
        }),
      });

      if (!res.ok) throw new Error(await readApiError(res));

      const data = await res.json();
      login(data.access_token, data.user);
      navigate("/", {
        state: data.created ? { notice: "New farmer account created successfully." } : undefined,
      });
    } catch (err) {
      setError(err.message || "Could not reach the server.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-shell">
        <aside className="auth-panel">
          <div className="auth-brand">
            <span className="auth-brand-mark"><BrandMark /></span>
            PlantVision
          </div>
          <div className="auth-panel-copy">
            <h2>Healthy crops start with better insight.</h2>
            <p>
              Detect leaf disease with AI, follow live weather and soil risk,
              and predict yield — all in one place.
            </p>
            <ul className="auth-highlights">
              <li><span>✓</span> AI disease detection with visual evidence</li>
              <li><span>✓</span> Live weather &amp; soil advisory</li>
              <li><span>✓</span> Personal farm insights &amp; yield forecast</li>
            </ul>
          </div>
        </aside>

        <section className="auth-form-wrap">
          <h1 className="auth-title">Welcome back</h1>
          <p className="auth-subtitle">Log in, or enter your details to create an account automatically.</p>

          <form onSubmit={handleSubmit} className="auth-form">
            <div className="auth-field">
              <label htmlFor="login-id">Phone number or email</label>
              <input
                id="login-id"
                required
                type="text"
                className="auth-input"
                value={phoneOrEmail}
                onChange={(e) => setPhoneOrEmail(e.target.value)}
              />
            </div>

            <div className="auth-field">
              <label htmlFor="login-pass">Password</label>
              <input
                id="login-pass"
                required
                type="password"
                className="auth-input"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Minimum 6 characters for new farmers"
              />
            </div>

            <div className="auth-field">
              <label htmlFor="login-name">Full name (new farmers only)</label>
              <input
                id="login-name"
                type="text"
                className="auth-input"
                value={fullName}
                onChange={(e) => setFullName(e.target.value.replace(/[0-9]/g, ""))}
                placeholder="Optional — we'll create your account"
                pattern="[^0-9]*"
                title="Full name must not contain numbers."
              />
            </div>

            <button type="submit" disabled={loading} className="auth-btn">
              {loading ? "Please wait..." : "Log In / Sign Up"}
            </button>

            {error && <p className="auth-error">{error}</p>}
          </form>

          <p className="auth-link-row">
            Want to fill in more details? <Link to="/register">Create an account</Link>
          </p>
        </section>
      </div>
    </div>
  );
}
