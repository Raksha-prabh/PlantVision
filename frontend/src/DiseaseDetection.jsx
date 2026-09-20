import { useState } from "react";

const API_URL = "http://127.0.0.1:8000/api/disease/predict";

export default function DiseaseDetection() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function handleFileChange(e) {
    const selected = e.target.files[0];
    if (!selected) return;

    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setResult(null);
    setError("");
  }

  async function handleAnalyze() {
    if (!file) {
      setError("Please select a leaf image first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch(API_URL, { method: "POST", body: formData });
      if (!res.ok) {
        const detail = await res.json().catch(() => ({}));
        throw new Error(detail.detail || "Prediction failed.");
      }
      const data = await res.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "Could not reach the server. Is the backend running?");
    } finally {
      setLoading(false);
    }
  }

  const isHealthy = result?.disease === "healthy";

  return (
    <div style={styles.page}>
      <h1 style={styles.title}>Jasmine Disease Detection</h1>
      <p style={styles.subtitle}>
        Upload a photo of a jasmine leaf to check for disease.
      </p>

      <div style={styles.card}>
        <input
          type="file"
          accept="image/*"
          onChange={handleFileChange}
          style={styles.fileInput}
        />

        {preview && (
          <img src={preview} alt="Leaf preview" style={styles.preview} />
        )}

        <button
          onClick={handleAnalyze}
          disabled={loading || !file}
          style={{
            ...styles.button,
            opacity: loading || !file ? 0.6 : 1,
            cursor: loading || !file ? "not-allowed" : "pointer",
          }}
        >
          {loading ? "Analyzing..." : "Analyze Leaf"}
        </button>

        {error && <p style={styles.error}>{error}</p>}
      </div>

      {result && (
        <div
          style={{
            ...styles.resultCard,
            borderLeft: `6px solid ${isHealthy ? "#2E8B3D" : "#E07B00"}`,
          }}
        >
          <h2 style={styles.resultTitle}>
            {result.recommendation.status}
          </h2>

          <p style={styles.resultRow}>
            <strong>Detected:</strong> {result.disease}
          </p>
          <p style={styles.resultRow}>
            <strong>Confidence:</strong>{" "}
            {(result.confidence * 100).toFixed(1)}%
          </p>

          <div style={styles.divider} />

          <p style={styles.resultRow}>
            <strong>Advice:</strong> {result.recommendation.advice}
          </p>
          <p style={styles.resultRow}>
            <strong>Fertilizer / Treatment:</strong>{" "}
            {result.recommendation.fertilizer}
          </p>

          <details style={styles.details}>
            <summary style={styles.summary}>All class scores</summary>
            <ul style={styles.scoreList}>
              {Object.entries(result.all_scores).map(([cls, score]) => (
                <li key={cls}>
                  {cls}: {(score * 100).toFixed(1)}%
                </li>
              ))}
            </ul>
          </details>
        </div>
      )}
    </div>
  );
}

const styles = {
  page: {
    maxWidth: 640,
    margin: "0 auto",
    padding: "32px 20px",
    fontFamily: "system-ui, -apple-system, sans-serif",
    color: "#1a1a1a",
  },
  title: { fontSize: 28, marginBottom: 6 },
  subtitle: { color: "#555", marginTop: 0, marginBottom: 24 },
  card: {
    border: "1px solid #ddd",
    borderRadius: 10,
    padding: 20,
    background: "#fff",
  },
  fileInput: { display: "block", marginBottom: 16 },
  preview: {
    width: "100%",
    maxHeight: 320,
    objectFit: "contain",
    borderRadius: 8,
    marginBottom: 16,
    background: "#f5f5f5",
  },
  button: {
    width: "100%",
    padding: "12px 16px",
    fontSize: 16,
    fontWeight: 600,
    color: "#fff",
    background: "#2E8B3D",
    border: "none",
    borderRadius: 8,
  },
  error: { color: "#c0392b", marginTop: 12, marginBottom: 0 },
  resultCard: {
    marginTop: 24,
    border: "1px solid #ddd",
    borderRadius: 10,
    padding: 20,
    background: "#fff",
  },
  resultTitle: { marginTop: 0, marginBottom: 12, fontSize: 20 },
  resultRow: { margin: "8px 0", lineHeight: 1.5 },
  divider: { height: 1, background: "#eee", margin: "16px 0" },
  details: { marginTop: 16 },
  summary: { cursor: "pointer", color: "#555" },
  scoreList: { marginTop: 8, paddingLeft: 20, color: "#555" },
};
