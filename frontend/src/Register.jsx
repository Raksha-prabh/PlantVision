import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "./auth-context";
import { readApiError } from "./apiError";

const API_URL = "http://127.0.0.1:8000/api/auth/register";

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
    <div style={styles.page}>
      <h1 style={styles.title}>Create an Account</h1>
      <form onSubmit={handleSubmit} style={styles.card}>
        <label style={styles.label}>Full Name</label>
        <input required minLength={2} value={form.full_name} onChange={(e) => updateField("full_name", e.target.value)} pattern="[^0-9]*" title="Full name must not contain numbers." style={styles.input} />

        <label style={styles.label}>Phone Number or Email</label>
        <input required minLength={3} value={form.phone_or_email} onChange={(e) => updateField("phone_or_email", e.target.value)} style={styles.input} />

        <label style={styles.label}>Password (minimum 6 characters)</label>
        <input required minLength={6} type="password" value={form.password} onChange={(e) => updateField("password", e.target.value)} style={styles.input} />

        <label style={styles.label}>Preferred Language</label>
        <select value={form.preferred_language} onChange={(e) => updateField("preferred_language", e.target.value)} style={styles.input}>
          <option value="en">English</option>
          <option value="kn">Kannada</option>
          <option value="hi">Hindi</option>
        </select>

        <label style={styles.label}>State</label>
        <input value={form.state} onChange={(e) => updateField("state", e.target.value)} style={styles.input} />

        <label style={styles.label}>District</label>
        <input value={form.district} onChange={(e) => updateField("district", e.target.value)} style={styles.input} />

        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? "Creating account..." : "Create Account"}
        </button>

        {error && <p style={styles.error}>{error}</p>}

        <p style={styles.linkRow}>
          Already have an account? <Link to="/login">Log in</Link>
        </p>
      </form>
    </div>
  );
}

const styles = {
  page: { maxWidth: 420, margin: "40px auto", padding: "0 20px", fontFamily: "system-ui, -apple-system, sans-serif", color: "#1a1a1a" },
  title: { fontSize: 26, marginBottom: 16, textAlign: "center" },
  card: { border: "1px solid #ddd", borderRadius: 10, padding: 24, background: "#fff", display: "flex", flexDirection: "column" },
  label: { fontSize: 14, fontWeight: 600, marginBottom: 6, marginTop: 12 },
  input: { padding: "10px 12px", fontSize: 15, border: "1px solid #ccc", borderRadius: 6 },
  button: { marginTop: 20, padding: "12px 16px", fontSize: 16, fontWeight: 600, color: "#fff", background: "#2E8B3D", border: "none", borderRadius: 8, cursor: "pointer" },
  error: { color: "#c0392b", marginTop: 12, marginBottom: 0 },
  linkRow: { textAlign: "center", marginTop: 16, fontSize: 14, color: "#555" },
};
