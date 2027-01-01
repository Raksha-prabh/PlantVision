import { useState } from "react";
import { useAuth } from "./auth-context";
import { readApiError } from "./apiError";
import { apiRequest, getSelectedFarmId } from "./farmApi";

export default function FarmFeedback({ predictionId, predictionType, suggestedResult, showTruthNote = true }) {
  const { token } = useAuth();
  const farmId = getSelectedFarmId();
  const [feedbackType, setFeedbackType] = useState("agree");
  const [comment, setComment] = useState("");
  const [correctedResult, setCorrectedResult] = useState("");
  const [harvest, setHarvest] = useState({ quantity: "", unit: "kg", scope: "per_plant_week", notes: "" });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState("");

  if (!token || !farmId || !predictionId) return null;

  const submitFeedback = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    setDone("");
    try {
      await apiRequest(`/api/farms/${farmId}/feedback`, {
        token,
        method: "POST",
        body: {
          prediction_id: predictionId,
          feedback_type: feedbackType,
          farmer_comment: comment || null,
          corrected_result: correctedResult || null,
        },
      });
      setComment("");
      setCorrectedResult("");
      setDone("Feedback saved and linked to this prediction.");
    } catch (err) {
      setError(err?.response ? await readApiError(err.response) : err.message);
    } finally {
      setSaving(false);
    }
  };

  const submitHarvest = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    setDone("");
    try {
      await apiRequest(`/api/farms/${farmId}/harvest`, {
        token,
        method: "POST",
        body: {
          harvest_quantity: Number(harvest.quantity),
          harvest_unit: harvest.unit,
          harvest_scope: harvest.scope,
          farmer_notes: harvest.notes || null,
        },
      });
      setHarvest({ quantity: "", unit: "kg", scope: "per_plant_week", notes: "" });
      setDone("Actual harvest recorded for this farm.");
    } catch (err) {
      setError(err?.response ? await readApiError(err.response) : err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div style={styles.box}>
      <h4 style={styles.title}>Farmer-AI collaboration</h4>
      {showTruthNote && (
        <p style={styles.helper}>
          Your feedback is stored separately from verified ground truth. It is never used to
          automatically retrain a model.
        </p>
      )}
      <form onSubmit={submitFeedback} style={styles.form}>
        <label style={styles.label}>
          Your response
          <select value={feedbackType} onChange={(event) => setFeedbackType(event.target.value)} style={styles.input}>
            <option value="agree">Agree with the AI result</option>
            <option value="disagree">Disagree with the AI result</option>
            <option value="observation">Add an observation</option>
            <option value="correction">Provide a corrected label</option>
          </select>
        </label>
        {(feedbackType === "disagree" || feedbackType === "correction") && (
          <label style={styles.label}>
            Corrected result {feedbackType === "correction" ? "(required)" : "(optional)"}
            <input
              required={feedbackType === "correction"}
              value={correctedResult}
              onChange={(event) => setCorrectedResult(event.target.value)}
              placeholder={suggestedResult || "e.g. rust"}
              style={styles.input}
            />
          </label>
        )}
        <label style={styles.label}>
          Your observation
          <textarea rows="2" value={comment} onChange={(event) => setComment(event.target.value)} style={styles.input} />
        </label>
        <button disabled={saving} style={styles.button}>{saving ? "Saving..." : "Save feedback"}</button>
      </form>

      {predictionType === "yield" && (
        <form onSubmit={submitHarvest} style={styles.form}>
          <h4 style={styles.subTitle}>Record actual harvested yield</h4>
          <div style={styles.row}>
            <label style={styles.label}>
              Quantity
              <input required type="number" step="0.001" min="0" value={harvest.quantity} onChange={(event) => setHarvest({ ...harvest, quantity: event.target.value })} style={styles.input} />
            </label>
            <label style={styles.label}>
              Unit
              <select value={harvest.unit} onChange={(event) => setHarvest({ ...harvest, unit: event.target.value })} style={styles.input}>
                <option value="kg">kg</option>
                <option value="g">g</option>
                <option value="tonne">tonne</option>
              </select>
            </label>
            <label style={styles.label}>
              Scope
              <select value={harvest.scope} onChange={(event) => setHarvest({ ...harvest, scope: event.target.value })} style={styles.input}>
                <option value="per_plant_week">Per plant / week</option>
                <option value="per_plant_month">Per plant / month</option>
                <option value="farm_total">Whole farm total</option>
              </select>
            </label>
          </div>
          <label style={styles.label}>
            Farmer notes
            <textarea rows="2" value={harvest.notes} onChange={(event) => setHarvest({ ...harvest, notes: event.target.value })} style={styles.input} />
          </label>
          <button disabled={saving} style={styles.button}>{saving ? "Saving..." : "Save harvest"}</button>
        </form>
      )}

      {error && <p style={styles.error}>{error}</p>}
      {done && <p style={styles.done}>{done}</p>}
    </div>
  );
}

const styles = {
  box: { marginTop: 18, padding: 16, border: "1px solid #e5e7eb", borderRadius: 12, background: "#f9fafb" },
  title: { margin: "0 0 6px", fontSize: 15, color: "#1E7A2E" },
  subTitle: { margin: "0 0 8px", fontSize: 14, color: "#374151" },
  helper: { margin: "0 0 12px", fontSize: 12, color: "#6b7280", lineHeight: 1.5 },
  form: { display: "grid", gap: 10, marginTop: 10 },
  row: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))", gap: 10 },
  label: { display: "grid", gap: 5, fontSize: 12, color: "#374151", fontWeight: 700 },
  input: { width: "100%", padding: "8px 9px", borderRadius: 8, border: "1px solid #ddd", fontSize: 13, fontFamily: "inherit", background: "#fff" },
  button: { justifySelf: "start", padding: "8px 13px", borderRadius: 8, border: "none", background: "#2E8B3D", color: "#fff", cursor: "pointer", fontWeight: 700, fontSize: 13 },
  error: { color: "#C0392B", fontSize: 12, marginBottom: 0 },
  done: { color: "#1E6A2C", fontSize: 12, marginBottom: 0 },
};
