import { useState } from "react";
import { useAuth } from "./auth-context";
import { getSelectedFarmId } from "./farmApi";

const API_URL = "http://127.0.0.1:8000/api/advisory/weather-soil";

export default function WeatherSoilAdvisory() {
  const { token } = useAuth();
  const farmId = getSelectedFarmId();
  const [location, setLocation] = useState("");
  const [soilPh, setSoilPh] = useState("");
  const [soilMoisture, setSoilMoisture] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setResult(null);

    if (!location || soilPh === "" || soilMoisture === "") {
      setError("Please fill in location, soil pH, and soil moisture.");
      return;
    }

    setLoading(true);
    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { Authorization: `Bearer ${token}` } : {}),
        },
        body: JSON.stringify({
          location,
          soil_ph: parseFloat(soilPh),
          soil_moisture: parseFloat(soilMoisture),
          farm_id: farmId || null,
        }),
      });

      if (!res.ok) {
        const detail = await res.json().catch(() => ({}));
        throw new Error(detail.detail || "Request failed.");
      }

      const data = await res.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "Could not reach the server.");
    } finally {
      setLoading(false);
    }
  }

  const riskColor = {
    Low: "#2E8B3D",
    Moderate: "#E07B00",
    High: "#C0392B",
  };

  return (
    <div style={styles.page}>
      <h1 style={styles.title}>Weather & Soil Advisory</h1>
      <p style={styles.subtitle}>
        Enter your location and current soil readings to check disease risk.
      </p>

      <form onSubmit={handleSubmit} style={styles.card}>
        <label style={styles.label}>Location (city/district)</label>
        <input
          type="text"
          value={location}
          onChange={(e) => setLocation(e.target.value)}
          placeholder="e.g. Mangaluru"
          style={styles.input}
        />

        <label style={styles.label}>Soil pH (0-14)</label>
        <input
          type="number"
          step="0.1"
          value={soilPh}
          onChange={(e) => setSoilPh(e.target.value)}
          placeholder="e.g. 6.5"
          style={styles.input}
        />

        <label style={styles.label}>Soil Moisture (%)</label>
        <input
          type="number"
          step="1"
          value={soilMoisture}
          onChange={(e) => setSoilMoisture(e.target.value)}
          placeholder="e.g. 45"
          style={styles.input}
        />

        <button type="submit" disabled={loading} style={styles.button}>
          {loading ? "Checking..." : "Check Risk"}
        </button>

        {error && <p style={styles.error}>{error}</p>}
      </form>

      {result && (
        <div
          style={{
            ...styles.resultCard,
            borderLeft: `6px solid ${riskColor[result.risk_assessment.risk_level]}`,
          }}
        >
          <h2 style={styles.resultTitle}>
            Risk Level:{" "}
            <span style={{ color: riskColor[result.risk_assessment.risk_level] }}>
              {result.risk_assessment.risk_level}
            </span>
          </h2>

          <p style={styles.row}>
            <strong>Location:</strong> {result.location}
          </p>
          <p style={styles.row}>
            <strong>Temperature:</strong> {result.weather.temperature_c}\u00b0C
          </p>
          <p style={styles.row}>
            <strong>Humidity:</strong> {result.weather.humidity_percent}%
          </p>
          <p style={styles.row}>
            <strong>Rain forecast (24h):</strong> {result.weather.rain_forecast_mm} mm
          </p>

          <div style={styles.divider} />

          <p style={styles.row}><strong>Why:</strong></p>
          <ul style={styles.reasonList}>
            {result.risk_assessment.reasons.map((r, i) => (
              <li key={i}>{r}</li>
            ))}
          </ul>
          {result.farm_environment_record_id && (
            <p style={styles.note}>Saved to your selected farm's environmental history.</p>
          )}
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
    fontFamily: "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif",
    color: "#1a1a1a",
  },
  title: { fontSize: 28, marginBottom: 6 },
  subtitle: { color: "#555", marginTop: 0, marginBottom: 24 },
  card: {
    border: "1px solid #ddd",
    borderRadius: 10,
    padding: 20,
    background: "#fff",
    display: "flex",
    flexDirection: "column",
  },
  label: { fontSize: 14, fontWeight: 600, marginBottom: 6, marginTop: 12 },
  input: {
    padding: "10px 12px",
    fontSize: 15,
    border: "1px solid #ccc",
    borderRadius: 6,
  },
  button: {
    marginTop: 20,
    padding: "12px 16px",
    fontSize: 16,
    fontWeight: 600,
    color: "#fff",
    background: "#2E8B3D",
    border: "none",
    borderRadius: 8,
    cursor: "pointer",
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
  row: { margin: "8px 0", lineHeight: 1.5 },
  divider: { height: 1, background: "#eee", margin: "16px 0" },
  reasonList: { marginTop: 4, paddingLeft: 20, color: "#444" },
  note: { fontSize: 13, color: "#1E6A2C", fontStyle: "italic", lineHeight: 1.5 },
};
