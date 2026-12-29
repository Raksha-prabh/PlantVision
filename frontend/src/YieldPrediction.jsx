import { useState } from "react";
import { useAuth } from "./auth-context";
import { getSelectedFarmId } from "./farmApi";
import FarmFeedback from "./FarmFeedback";

const API_URL = "http://127.0.0.1:8000/api/yield/predict";

export default function YieldPrediction() {
  const { token } = useAuth();
  const farmId = getSelectedFarmId();
  const [form, setForm] = useState({
    disease: "healthy",
    disease_confidence: 0.9,
    temperature_c: 27,
    humidity_percent: 60,
    rainfall_mm: 3,
    soil_ph: 6.5,
    soil_moisture_percent: 50,
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function updateField(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setResult(null);
    setLoading(true);

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          ...form,
          disease_confidence: parseFloat(form.disease_confidence),
          temperature_c: parseFloat(form.temperature_c),
          humidity_percent: parseFloat(form.humidity_percent),
          rainfall_mm: parseFloat(form.rainfall_mm),
          soil_ph: parseFloat(form.soil_ph),
          soil_moisture_percent: parseFloat(form.soil_moisture_percent),
          farm_id: farmId || null,
        }),
      });

      if (!res.ok) {
        const detail = await res.json().catch(() => ({}));
        throw new Error(detail.detail || "Request failed.");
      }

      setResult(await res.json());
    } catch (err) {
      setError(err.message || "Could not reach the server.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={styles.page}>
      <h1 style={styles.title}>Yield Prediction</h1>
      <p style={styles.subtitle}>
        Combine disease status with weather and soil data to estimate flower yield.
      </p>

      <form onSubmit={handleSubmit} style={styles.card}>
        <label style={styles.label}>Detected Disease</label>
        <select
          value={form.disease}
          onChange={(e) => updateField("disease", e.target.value)}
          style={styles.input}
        >
          <option value="healthy">Healthy</option>
          <option value="multiple">Multiple / Mixed Symptoms</option>
          <option value="rust">Rust</option>
        </select>

        <label style={styles.label}>Disease Detection Confidence (0-1)</label>
        <input
          type="number" step="0.01" min="0" max="1"
          value={form.disease_confidence}
          onChange={(e) => updateField("disease_confidence", e.target.value)}
          style={styles.input}
        />

        <div style={styles.row2}>
          <div style={styles.col}>
            <label style={styles.label}>Temperature (\u00b0C)</label>
            <input type="number" step="0.1" value={form.temperature_c}
              onChange={(e) => updateField("temperature_c", e.target.value)} style={styles.input} />
          </div>
          <div style={styles.col}>
            <label style={styles.label}>Humidity (%)</label>
            <input type="number" step="1" value={form.humidity_percent}
              onChange={(e) => updateField("humidity_percent", e.target.value)} style={styles.input} />
          </div>
        </div>

        <div style={styles.row2}>
          <div style={styles.col}>
            <label style={styles.label}>Rainfall (mm)</label>
            <input type="number" step="0.1" value={form.rainfall_mm}
              onChange={(e) => updateField("rainfall_mm", e.target.value)} style={styles.input} />
          </div>
          <div style={styles.col}>
            <label style={styles.label}>Soil pH</label>
            <input type="number" step="0.1" value={form.soil_ph}
              onChange={(e) => updateField("soil_ph", e.target.value)} style={styles.input} />
          </div>
        </div>

        <label style={styles.label}>Soil Moisture (%)</label>
        <input type="number" step="1" value={form.soil_moisture_percent}
          onChange={(e) => updateField("soil_moisture_percent", e.target.value)} style={styles.input} />

        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? "Predicting..." : "Predict Yield"}
        </button>

        {error && <p style={styles.error}>{error}</p>}
      </form>

      {result && (
        <div style={styles.resultCard}>
          <h2 style={styles.resultTitle}>Estimated Yield</h2>
          <p style={styles.bigNumber}>
            {result.predicted_yield_kg_per_plant_per_week} kg
            <span style={styles.unit}> / plant / week</span>
          </p>
          <p style={styles.row}>
            <strong>Monthly projection:</strong>{" "}
            {result.predicted_yield_kg_per_plant_per_month} kg / plant
          </p>
          <div style={styles.divider} />
          <p style={styles.note}>{result.note}</p>
          {result.farm_record_id && (
            <p style={styles.note}>
              This prediction is stored with its inputs. Add the actual harvest below to turn it
              into a real training row in the Live Dataset.
            </p>
          )}
          <FarmFeedback
            predictionId={result.farm_record_id}
            predictionType="yield"
            suggestedResult={String(result.predicted_yield_kg_per_plant_per_week)}
          />
        </div>
      )}
    </div>
  );
}

const styles = {
  page: { maxWidth: 640, margin: "0 auto", padding: "32px 20px", fontFamily: "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif", color: "#1a1a1a" },
  title: { fontSize: 28, marginBottom: 6 },
  subtitle: { color: "#555", marginTop: 0, marginBottom: 24 },
  card: { border: "1px solid #ddd", borderRadius: 10, padding: 20, background: "#fff", display: "flex", flexDirection: "column" },
  label: { fontSize: 14, fontWeight: 600, marginBottom: 6, marginTop: 12 },
  input: { padding: "10px 12px", fontSize: 15, border: "1px solid #ccc", borderRadius: 6, width: "100%", boxSizing: "border-box" },
  row2: { display: "flex", gap: 12 },
  col: { flex: 1 },
  button: { marginTop: 20, padding: "12px 16px", fontSize: 16, fontWeight: 600, color: "#fff", background: "#2E8B3D", border: "none", borderRadius: 8, cursor: "pointer" },
  error: { color: "#c0392b", marginTop: 12, marginBottom: 0 },
  resultCard: { marginTop: 24, border: "1px solid #ddd", borderRadius: 10, padding: 20, background: "#fff" },
  resultTitle: { marginTop: 0, marginBottom: 8, fontSize: 20 },
  bigNumber: { fontSize: 32, fontWeight: 700, color: "#2E8B3D", margin: "8px 0" },
  unit: { fontSize: 16, fontWeight: 400, color: "#555" },
  row: { margin: "8px 0", lineHeight: 1.5 },
  divider: { height: 1, background: "#eee", margin: "16px 0" },
  note: { fontSize: 13, color: "#777", fontStyle: "italic", lineHeight: 1.5 },
};
