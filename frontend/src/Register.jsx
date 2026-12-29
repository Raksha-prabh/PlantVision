import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "./auth-context";
import { readApiError } from "./apiError";

const API_URL = "http://127.0.0.1:8000/api/auth/register";

function BrandMark() {
  return (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M11 20A7 7 0 0 1 4 13c0-6 6-9 16-9 0 10-3 16-9 16Z" />
      <path d="M4 21c2-6 6-9 12-11" />
    </svg>
  );
}

export default function Register() {
  const [form, setForm] = useState({
    full_name: "", phone_or_email: "", password: "",
    preferred_language: "en", state: "", district: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  function updateField(field, value) {
    const nextValue = field === "full_name" ? value.replace(/[0-9]/g, "") : value;
    setForm((prev) => ({ ...prev, [field]: nextValue }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...form,
          full_name: form.full_name.trim(),
          phone_or_email: form.phone_or_email.trim(),
        }),
      });

      if (!res.ok) throw new Error(await readApiError(res));

      const data = await res.json();
      login(data.access_token, data.user);
      navigate("/", { state: { notice: "Account created successfully." } });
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
            <h2>Join farmers growing with confidence.</h2>
            <p>
              Create your account to save farm history, get personalized
              insights, and receive guidance in your language.
            </p>
            <ul className="auth-highlights">
              <li><span>✓</span> Free, private farm memory</li>
              <li><span>✓</span> Disease, weather, soil &amp; yield tools</li>
              <li><span>✓</span> English, Kannada &amp; Hindi support</li>
            </ul>
          </div>
        </aside>

        <section className="auth-form-wrap">
          <h1 className="auth-title">Create your account</h1>
          <p className="auth-subtitle">A few details and you're ready to go.</p>

          <form onSubmit={handleSubmit} className="auth-form">
            <div className="auth-field">
              <label htmlFor="reg-name">Full name</label>
              <input
                id="reg-name"
                required
                minLength={2}
                className="auth-input"
                value={form.full_name}
                onChange={(e) => updateField("full_name", e.target.value)}
                pattern="[^0-9]*"
                title="Full name must not contain numbers."
              />
            </div>

            <div className="auth-field">
              <label htmlFor="reg-id">Phone number or email</label>
              <input
                id="reg-id"
                required
                minLength={3}
                className="auth-input"
                value={form.phone_or_email}
                onChange={(e) => updateField("phone_or_email", e.target.value)}
              />
            </div>

            <div className="auth-field">
              <label htmlFor="reg-pass">Password (minimum 6 characters)</label>
              <input
                id="reg-pass"
                required
                minLength={6}
                type="password"
                className="auth-input"
                value={form.password}
                onChange={(e) => updateField("password", e.target.value)}
              />
            </div>

            <div className="auth-field">
              <label htmlFor="reg-lang">Preferred language</label>
              <select
                id="reg-lang"
                className="auth-input"
                value={form.preferred_language}
                onChange={(e) => updateField("preferred_language", e.target.value)}
              >
                <option value="en">English</option>
                <option value="kn">Kannada</option>
                <option value="hi">Hindi</option>
              </select>
            </div>

            <div className="auth-grid-2">
              <div className="auth-field">
                <label htmlFor="reg-state">State</label>
                <input
                  id="reg-state"
                  className="auth-input"
                  value={form.state}
                  onChange={(e) => updateField("state", e.target.value)}
                />
              </div>
              <div className="auth-field">
                <label htmlFor="reg-district">District</label>
                <input
                  id="reg-district"
                  className="auth-input"
                  value={form.district}
                  onChange={(e) => updateField("district", e.target.value)}
                />
              </div>
            </div>

            <button type="submit" disabled={loading} className="auth-btn">
              {loading ? "Creating account..." : "Create Account"}
            </button>

            {error && <p className="auth-error">{error}</p>}
          </form>

          <p className="auth-link-row">
            Already have an account? <Link to="/login">Log in</Link>
          </p>
        </section>
      </div>
    </div>
  );
}
