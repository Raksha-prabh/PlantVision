import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { useAuth } from "./auth-context";
import { readApiError } from "./apiError";

const API_URL = "http://127.0.0.1:8000/api/auth/login";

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
    <div style={styles.page}>
      <h1 style={styles.title}>Log In</h1>
      <form onSubmit={handleSubmit} style={styles.card}>
        <label style={styles.label}>Phone Number or Email</label>
        <input
          required type="text" value={phoneOrEmail}
          onChange={(e) => setPhoneOrEmail(e.target.value)}
          style={styles.input}
        />

        <label style={styles.label}>Password (minimum 6 characters for new farmers)</label>
        <input
          required type="password" value={password}
          onChange={(e) => setPassword(e.target.value)}
          style={styles.input}
        />

        <label style={styles.label}>Full Name (new farmers only)</label>
        <input
          type="text" value={fullName}
          onChange={(e) => setFullName(e.target.value.replace(/[0-9]/g, ""))}
          placeholder="Optional - we'll create your account automatically"
          pattern="[^0-9]*"
          title="Full name must not contain numbers."
          style={styles.input}
        />

        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? "Please wait..." : "Log In / Sign Up"}
        </button>

        {error && <p style={styles.error}>{error}</p>}

        <p style={styles.linkRow}>
          Want to fill in more details? <Link to="/register">Create an account</Link>
        </p>
      </form>
    </div>
  );
}

const styles = {
  page: { maxWidth: 420, margin: "60px auto", padding: "0 20px", fontFamily: "system-ui, -apple-system, sans-serif", color: "#1a1a1a" },
  title: { fontSize: 26, marginBottom: 16, textAlign: "center" },
  card: { border: "1px solid #ddd", borderRadius: 10, padding: 24, background: "#fff", display: "flex", flexDirection: "column" },
  label: { fontSize: 14, fontWeight: 600, marginBottom: 6, marginTop: 12 },
  input: { padding: "10px 12px", fontSize: 15, border: "1px solid #ccc", borderRadius: 6 },
  button: { marginTop: 20, padding: "12px 16px", fontSize: 16, fontWeight: 600, color: "#fff", background: "#2E8B3D", border: "none", borderRadius: 8, cursor: "pointer" },
  error: { color: "#c0392b", marginTop: 12, marginBottom: 0 },
  linkRow: { textAlign: "center", marginTop: 16, fontSize: 14, color: "#555" },
};
