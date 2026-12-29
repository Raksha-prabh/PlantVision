import { useCallback, useEffect, useState } from "react";
import { API_BASE, apiRequest, getSelectedFarmId } from "./farmApi";
import { readApiError } from "./apiError";
import { useAuth } from "./auth-context";

const CLASS_LABELS = ["healthy", "multiple", "rust"];

export default function LiveDataset() {
  const { token } = useAuth();
  const farmId = getSelectedFarmId();
  const [summary, setSummary] = useState(null);
  const [captures, setCaptures] = useState([]);
  const [yieldRows, setYieldRows] = useState([]);
  const [labels, setLabels] = useState({});
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    setError("");
    try {
      const [summaryData, captureData, yieldData] = await Promise.all([
        apiRequest("/api/datasets/summary", { token }),
        apiRequest("/api/datasets/leaf-captures?limit=100", { token }),
        apiRequest("/api/datasets/yield/preview", { token }),
      ]);
      setSummary(summaryData);
      setCaptures(captureData);
      setYieldRows(yieldData.rows || []);
      const nextLabels = {};
      captureData.forEach((capture) => {
        nextLabels[capture.id] = capture.verified_label || capture.predicted_label;
      });
      setLabels(nextLabels);
    } catch (err) {
      setError((await readApiError(err.response)) || err.message || "Could not load the live dataset.");
    }
  }, [token]);

  useEffect(() => {
    queueMicrotask(() => {
      load();
    });
  }, [load]);

  async function submitLabel(capture, status) {
    if (status === "verified" && !labels[capture.id]) {
      setError("Choose the confirmed label before verifying.");
      return;
    }
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await apiRequest(`/api/datasets/leaf-captures/${capture.id}/label`, {
        token,
        method: "POST",
        body: {
          verified_label: status === "verified" ? labels[capture.id] : undefined,
          verification_status: status,
        },
      });
      setNotice(
        status === "verified"
          ? "Capture verified and ready for dataset export."
          : "Capture excluded from the training dataset."
      );
      await load();
    } catch (err) {
      setError((await readApiError(err.response)) || err.message || "Could not save the label.");
    } finally {
      setBusy(false);
    }
  }

  async function prepareDataset() {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const result = await apiRequest("/api/datasets/leaf/prepare", {
        token,
        method: "POST",
        body: {},
      });
      setNotice(`${result.total} verified captures copied to ${result.directory}.`);
      await load();
    } catch (err) {
      setError((await readApiError(err.response)) || err.message || "Could not prepare the leaf dataset.");
    } finally {
      setBusy(false);
    }
  }

  async function downloadYieldCsv() {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const response = await fetch(`${API_BASE}/api/datasets/yield/export`, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });
      if (!response.ok) {
        const failure = new Error("Could not export the live yield dataset.");
        failure.response = response;
        throw failure;
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "live_yield_dataset.csv";
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
      setNotice(`${response.headers.get("X-Row-Count") || "0"} real yield rows exported.`);
    } catch (err) {
      setError((await readApiError(err.response)) || err.message || "Could not export the live yield dataset.");
    } finally {
      setBusy(false);
    }
  }

  const cards = [
    { label: "Captured leaves", value: summary?.leaf_captures?.total ?? "–" },
    { label: "Awaiting verification", value: summary?.leaf_captures?.pending ?? "–" },
    { label: "Verified captures", value: summary?.leaf_captures?.verified ?? "–" },
    { label: "Real yield rows", value: summary?.live_yield_rows ?? "–" },
    { label: "Public Kaggle images", value: summary?.images?.base_public_dataset ?? "–" },
    { label: "Imported public images", value: summary?.images?.public_imports ?? "–" },
    { label: "Curated live images", value: summary?.images?.curated_live ?? "–" },
  ];

  return (
    <div style={styles.page}>
      <h1 style={styles.title}>Live Dataset</h1>
      <p style={styles.subtitle}>
        New jasmine scans and real harvest results become training data here. Verify each
        captured leaf before it is included in the next model training run.
      </p>

      {error && <div style={styles.errorBox}>{error}</div>}
      {notice && <div style={styles.noticeBox}>{notice}</div>}

      <div style={styles.statGrid}>
        {cards.map((card) => (
          <div key={card.label} style={styles.statCard}>
            <div style={styles.statValue}>{card.value}</div>
            <div style={styles.statLabel}>{card.label}</div>
          </div>
        ))}
      </div>

      <div style={styles.actions}>
        <button onClick={prepareDataset} disabled={busy} style={styles.primaryBtn}>
          Prepare verified leaves
        </button>
        <button onClick={downloadYieldCsv} disabled={busy} style={styles.secondaryBtn}>
          Download live yield CSV
        </button>
        <button onClick={load} disabled={busy} style={styles.secondaryBtn}>
          Refresh
        </button>
      </div>

      <section style={styles.card}>
        <h2 style={styles.sectionTitle}>Captured leaf images</h2>
        <p style={styles.sectionHint}>
          {farmId
            ? `Showing scans linked to the selected farm (${farmId}), plus unlinked captures.`
            : "Showing all of your captures."}
        </p>
        {captures.length === 0 ? (
          <p style={styles.empty}>
            No captures yet. Scan a leaf in Disease Detection and keep “Add to live dataset” enabled.
          </p>
        ) : (
          <div style={styles.tableWrap}>
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Image</th>
                  <th style={styles.th}>AI prediction</th>
                  <th style={styles.th}>Confidence</th>
                  <th style={styles.th}>Source</th>
                  <th style={styles.th}>Status</th>
                  <th style={styles.th}>Confirm label</th>
                  <th style={styles.th}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {captures.map((capture) => (
                  <tr key={capture.id}>
                    <td style={styles.td}>
                      <a href={capture.image_url} target="_blank" rel="noreferrer">
                        <img src={capture.image_url} alt="Captured leaf" style={styles.thumb} />
                      </a>
                    </td>
                    <td style={styles.td}>{capture.predicted_label}</td>
                    <td style={styles.td}>
                      {capture.confidence == null
                        ? "–"
                        : `${(capture.confidence * 100).toFixed(1)}%`}
                    </td>
                    <td style={styles.td}>{capture.source}</td>
                    <td style={styles.td}>
                      <span
                        style={{
                          ...styles.badge,
                          background:
                            capture.verification_status === "verified"
                              ? "#e8f6ea"
                              : capture.verification_status === "rejected"
                                ? "#fdecea"
                                : "#fff4e5",
                          color:
                            capture.verification_status === "verified"
                              ? "#1e7a2e"
                              : capture.verification_status === "rejected"
                                ? "#c0392b"
                                : "#a05a00",
                        }}
                      >
                        {capture.verification_status}
                      </span>
                    </td>
                    <td style={styles.td}>
                      <select
                        value={labels[capture.id] || ""}
                        onChange={(event) =>
                          setLabels((current) => ({ ...current, [capture.id]: event.target.value }))
                        }
                        style={styles.select}
                      >
                        {CLASS_LABELS.map((label) => (
                          <option key={label} value={label}>
                            {label}
                          </option>
                        ))}
                      </select>
                    </td>
                    <td style={styles.td}>
                      <div style={styles.rowActions}>
                        <button
                          onClick={() => submitLabel(capture, "verified")}
                          disabled={busy}
                          style={styles.smallPrimary}
                        >
                          Verify
                        </button>
                        <button
                          onClick={() => submitLabel(capture, "rejected")}
                          disabled={busy}
                          style={styles.smallSecondary}
                        >
                          Reject
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section style={styles.card}>
        <h2 style={styles.sectionTitle}>Real yield rows</h2>
        <p style={styles.sectionHint}>
          A row is created when a yield prediction is paired with the actual harvest reported in
          Farm Feedback within 14 days.
        </p>
        {yieldRows.length === 0 ? (
          <p style={styles.empty}>
            No complete rows yet. Run a yield prediction, then record the actual harvest using the
            feedback form on the prediction result.
          </p>
        ) : (
          <div style={styles.tableWrap}>
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Disease</th>
                  <th style={styles.th}>Temperature</th>
                  <th style={styles.th}>Humidity</th>
                  <th style={styles.th}>Rainfall</th>
                  <th style={styles.th}>Soil pH</th>
                  <th style={styles.th}>Moisture</th>
                  <th style={styles.th}>Actual yield</th>
                  <th style={styles.th}>Recorded</th>
                </tr>
              </thead>
              <tbody>
                {yieldRows.map((row) => (
                  <tr key={`${row.prediction_id}-${row.harvest_id}`}>
                    <td style={styles.td}>{row.disease}</td>
                    <td style={styles.td}>{row.temperature_c}</td>
                    <td style={styles.td}>{row.humidity_percent}</td>
                    <td style={styles.td}>{row.rainfall_mm}</td>
                    <td style={styles.td}>{row.soil_ph}</td>
                    <td style={styles.td}>{row.soil_moisture_percent}</td>
                    <td style={styles.td}>
                      <strong>{row.yield_kg_per_plant_per_week} kg</strong> / plant / week
                    </td>
                    <td style={styles.td}>
                      {row.recorded_at ? new Date(row.recorded_at).toLocaleDateString() : "–"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section style={styles.card}>
        <h2 style={styles.sectionTitle}>Add public data and retrain</h2>
        <p style={styles.sectionHint}>
          The original Kaggle Night Jasmine dataset is already included. To add another public
          dataset, import it with explicit class mapping, then rebuild the splits and models.
        </p>
        <pre style={styles.code}>
          {`python import_public_dataset.py --source-dir "path/to/dataset" --map '{"Healthy":"healthy"}'\npython split_dataset.py\npython train_disease_model.py\npython train_yield_model.py`}
        </pre>
      </section>
    </div>
  );
}

const styles = {
  page: {
    maxWidth: 1180,
    margin: "0 auto",
    padding: "32px 20px",
    fontFamily: "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif",
    color: "#1a1a1a",
  },
  title: { fontSize: 28, marginBottom: 6 },
  subtitle: { color: "#555", marginTop: 0, marginBottom: 24, lineHeight: 1.5 },
  errorBox: {
    padding: 12,
    marginBottom: 16,
    borderRadius: 8,
    background: "#fdecea",
    color: "#c0392b",
    border: "1px solid #f5c6cb",
  },
  noticeBox: {
    padding: 12,
    marginBottom: 16,
    borderRadius: 8,
    background: "#e8f6ea",
    color: "#1e7a2e",
    border: "1px solid #bfe3c6",
  },
  statGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
    gap: 12,
    marginBottom: 20,
  },
  statCard: {
    border: "1px solid #e5e7eb",
    borderRadius: 12,
    background: "#fff",
    padding: 16,
  },
  statValue: { fontSize: 26, fontWeight: 700, color: "#2E8B3D" },
  statLabel: { fontSize: 13, color: "#666", marginTop: 4 },
  actions: { display: "flex", gap: 10, marginBottom: 24, flexWrap: "wrap" },
  primaryBtn: {
    padding: "10px 16px",
    fontWeight: 600,
    color: "#fff",
    background: "#2E8B3D",
    border: "none",
    borderRadius: 8,
    cursor: "pointer",
  },
  secondaryBtn: {
    padding: "10px 16px",
    fontWeight: 600,
    color: "#374151",
    background: "#f3f5f3",
    border: "1px solid #ddd",
    borderRadius: 8,
    cursor: "pointer",
  },
  smallPrimary: {
    padding: "6px 10px",
    fontSize: 13,
    fontWeight: 600,
    color: "#fff",
    background: "#2E8B3D",
    border: "none",
    borderRadius: 6,
    cursor: "pointer",
  },
  smallSecondary: {
    padding: "6px 10px",
    fontSize: 13,
    fontWeight: 600,
    color: "#c0392b",
    background: "#fff",
    border: "1px solid #e5b4ae",
    borderRadius: 6,
    cursor: "pointer",
  },
  card: {
    border: "1px solid #e5e7eb",
    borderRadius: 14,
    background: "#fff",
    padding: 20,
    marginBottom: 20,
  },
  sectionTitle: { marginTop: 0, marginBottom: 6, fontSize: 19 },
  sectionHint: { color: "#666", fontSize: 14, marginTop: 0, marginBottom: 16 },
  empty: { color: "#777", fontStyle: "italic", marginBottom: 0 },
  tableWrap: { overflowX: "auto" },
  table: { width: "100%", borderCollapse: "collapse", fontSize: 14 },
  th: { textAlign: "left", padding: "10px 8px", borderBottom: "2px solid #eee", color: "#555" },
  td: { padding: "10px 8px", borderBottom: "1px solid #f0f0f0", verticalAlign: "middle" },
  thumb: { width: 54, height: 54, objectFit: "cover", borderRadius: 6, display: "block" },
  badge: { padding: "3px 8px", borderRadius: 999, fontSize: 12, fontWeight: 600 },
  select: { padding: "6px 8px", border: "1px solid #ccc", borderRadius: 6 },
  rowActions: { display: "flex", gap: 6 },
  code: {
    background: "#1f2937",
    color: "#e5e7eb",
    padding: 16,
    borderRadius: 10,
    overflowX: "auto",
    fontSize: 13,
    lineHeight: 1.6,
    marginBottom: 0,
  },
};
