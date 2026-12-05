import { useCallback, useEffect, useState } from "react";
import { useAuth } from "./auth-context";
import { readApiError } from "./apiError";
import { apiRequest, clearSelectedFarm, getSelectedFarmId, selectFarm } from "./farmApi";

const BASIS_LABELS = {
  correlation: "Correlation, not cause",
  observation: "Recorded observation",
  comparison: "Farmer-reported comparison",
  verified_metrics: "Verified records only",
  insufficient_data: "Insufficient data",
};

function formatDate(value) {
  if (!value) return "—";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? String(value) : date.toLocaleString();
}

function formatNumber(value, suffix = "") {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
  return `${Number(value)}${suffix}`;
}

function numberOrNull(value) {
  if (value === "" || value === null || value === undefined) return null;
  const parsed = Number(value);
  return Number.isNaN(parsed) ? null : parsed;
}

function LineChart({ points, valueKey, color, label, unit = "" }) {
  const values = points
    .map((point, index) => ({ x: index, y: Number(point[valueKey]) }))
    .filter((point) => Number.isFinite(point.y));
  if (!values.length) {
    return <div style={styles.emptyChart}>No readings yet for this chart.</div>;
  }

  const width = 320;
  const height = 120;
  const pad = 22;
  const min = Math.min(...values.map((point) => point.y));
  const max = Math.max(...values.map((point) => point.y));
  const span = max - min || 1;
  const x = (index) => pad + (index / Math.max(1, values.length - 1)) * (width - pad * 2);
  const y = (value) => height - pad - ((value - min) / span) * (height - pad * 2);
  const path = values.map((point, index) => `${x(index)},${y(point.y)}`).join(" ");

  return (
    <div style={styles.chartCard}>
      <div style={styles.chartTitle}>{label}</div>
      <svg viewBox={`0 0 ${width} ${height}`} style={styles.chartSvg} role="img" aria-label={label}>
        <line x1={pad} y1={height - pad} x2={width - pad} y2={height - pad} style={styles.chartAxis} />
        <line x1={pad} y1={pad} x2={pad} y2={height - pad} style={styles.chartAxis} />
        <polyline points={path} fill="none" stroke={color} strokeWidth="2.5" strokeLinejoin="round" />
        {values.map((point, index) => (
          <circle key={`${valueKey}-${index}`} cx={x(index)} cy={y(point.y)} r="2.8" fill={color} />
        ))}
      </svg>
      <div style={styles.chartRange}>
        <span>{formatNumber(min.toFixed(1), unit)}</span>
        <span>{formatNumber(max.toFixed(1), unit)}</span>
      </div>
    </div>
  );
}

function Section({ title, subtitle, children }) {
  return (
    <section style={styles.section}>
      <div style={styles.sectionHeader}>
        <h2 style={styles.sectionTitle}>{title}</h2>
        {subtitle && <p style={styles.sectionSubtitle}>{subtitle}</p>}
      </div>
      {children}
    </section>
  );
}

function StatCard({ label, value, hint, accent = "#2E8B3D" }) {
  return (
    <div style={{ ...styles.statCard, borderTopColor: accent }}>
      <div style={styles.statLabel}>{label}</div>
      <div style={{ ...styles.statValue, color: accent }}>{value}</div>
      {hint && <div style={styles.statHint}>{hint}</div>}
    </div>
  );
}

function DataTable({ headers, rows }) {
  if (!rows.length) return <div style={styles.emptyState}>No records recorded yet.</div>;
  return (
    <div style={styles.tableWrap}>
      <table style={styles.table}>
        <thead>
          <tr>{headers.map((header) => <th key={header} style={styles.th}>{header}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row, rowIndex) => (
            <tr key={rowIndex}>
              {row.map((cell, cellIndex) => (
                <td key={cellIndex} style={styles.td}>{cell ?? "—"}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function InsightCard({ insight }) {
  return (
    <div style={styles.insightCard}>
      <div style={styles.insightTop}>
        <h3 style={styles.insightTitle}>{insight.title}</h3>
        <span style={styles.basisPill}>{BASIS_LABELS[insight.basis] || insight.basis}</span>
      </div>
      <p style={styles.insightMessage}>{insight.message}</p>
      <p style={styles.insightMeta}>
        Observations used: <strong>{insight.observations_used}</strong>
      </p>
      {insight.supporting_records?.length > 0 && (
        <div style={styles.supportBox}>
          <span style={styles.supportLabel}>Supporting records</span>
          <div style={styles.supportList}>
            {insight.supporting_records.map((record, index) => (
              <span key={index} style={styles.supportItem}>
                {record.type} #{record.id} · {formatDate(record.date)}
              </span>
            ))}
          </div>
        </div>
      )}
      {insight.caveat && <p style={styles.caveat}>{insight.caveat}</p>}
    </div>
  );
}

export default function FarmInsights() {
  const { token } = useAuth();
  const [farms, setFarms] = useState([]);
  const [farmId, setFarmId] = useState(getSelectedFarmId());
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [farmForm, setFarmForm] = useState({ farm_name: "", location: "", crop_type: "", farm_size: "" });
  const [observationForm, setObservationForm] = useState({
    observation_type: "field note",
    observation_value: "",
    description: "",
  });
  const [environmentForm, setEnvironmentForm] = useState({
    temperature: "",
    humidity: "",
    rainfall: "",
    soil_ph: "",
    soil_moisture: "",
  });
  const [harvestForm, setHarvestForm] = useState({
    harvest_quantity: "",
    harvest_unit: "kg",
    harvest_scope: "per_plant_week",
    farmer_notes: "",
  });

  const reportError = async (err) => {
    const message = err?.response ? await readApiError(err.response) : err.message;
    setError(message || "Could not complete the request.");
  };

  const loadDashboard = useCallback(
    async (id) => {
      if (!id || !token) return;
      setLoading(true);
      setError("");
      try {
        const [history, insights, trends, disease, yields] = await Promise.all([
          apiRequest(`/api/farms/${id}/history`, { token }),
          apiRequest(`/api/farms/${id}/insights`, { token }),
          apiRequest(`/api/farms/${id}/environment-trends`, { token }),
          apiRequest(`/api/farms/${id}/disease-history`, { token }),
          apiRequest(`/api/farms/${id}/yield-history`, { token }),
        ]);
        setDashboard({ history, insights, trends, disease, yields });
      } catch (err) {
        await reportError(err);
      } finally {
        setLoading(false);
      }
    },
    [token]
  );

  const loadFarms = useCallback(async () => {
    if (!token) return;
    setError("");
    try {
      const data = await apiRequest("/api/farms/", { token });
      setFarms(data.farms);
      const saved = getSelectedFarmId();
      const savedExists = data.farms.some((farm) => farm.id === saved);
      const nextId = savedExists ? saved : data.farms[0]?.id || null;
      if (nextId) {
        selectFarm(nextId);
        setFarmId(nextId);
        await loadDashboard(nextId);
      } else {
        clearSelectedFarm();
        setFarmId(null);
        setDashboard(null);
      }
    } catch (err) {
      await reportError(err);
    }
  }, [token, loadDashboard]);

  useEffect(() => {
    queueMicrotask(() => {
      loadFarms();
    });
  }, [loadFarms]);

  const handleCreateFarm = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    setNotice("");
    try {
      const created = await apiRequest("/api/farms/", {
        token,
        method: "POST",
        body: {
          ...farmForm,
          farm_size: numberOrNull(farmForm.farm_size),
        },
      });
      selectFarm(created.id);
      setFarmId(created.id);
      setFarms((current) => [created, ...current]);
      setFarmForm({ farm_name: "", location: "", crop_type: "", farm_size: "" });
      setNotice(`Farm "${created.farm_name}" is now your selected farm.`);
      await loadDashboard(created.id);
    } catch (err) {
      await reportError(err);
    } finally {
      setSaving(false);
    }
  };

  const handleAddRecord = async (event, kind) => {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      if (kind === "observation") {
        await apiRequest(`/api/farms/${farmId}/observations`, {
          token,
          method: "POST",
          body: observationForm,
        });
        setObservationForm({ observation_type: "field note", observation_value: "", description: "" });
      } else if (kind === "environment") {
        await apiRequest(`/api/farms/${farmId}/environment`, {
          token,
          method: "POST",
          body: {
            temperature: numberOrNull(environmentForm.temperature),
            humidity: numberOrNull(environmentForm.humidity),
            rainfall: numberOrNull(environmentForm.rainfall),
            soil_ph: numberOrNull(environmentForm.soil_ph),
            soil_moisture: numberOrNull(environmentForm.soil_moisture),
          },
        });
        setEnvironmentForm({ temperature: "", humidity: "", rainfall: "", soil_ph: "", soil_moisture: "" });
      } else {
        await apiRequest(`/api/farms/${farmId}/harvest`, {
          token,
          method: "POST",
          body: {
            harvest_quantity: numberOrNull(harvestForm.harvest_quantity),
            harvest_unit: harvestForm.harvest_unit,
            harvest_scope: harvestForm.harvest_scope,
            farmer_notes: harvestForm.farmer_notes || null,
          },
        });
        setHarvestForm({
          harvest_quantity: "",
          harvest_unit: "kg",
          harvest_scope: "per_plant_week",
          farmer_notes: "",
        });
      }
      setNotice("Record saved. Historical analysis has been refreshed.");
      await loadDashboard(farmId);
    } catch (err) {
      await reportError(err);
    } finally {
      setSaving(false);
    }
  };

  const handleFarmChange = (event) => {
    const id = Number(event.target.value);
    selectFarm(id);
    setFarmId(id);
    setDashboard(null);
    loadDashboard(id);
  };

  const history = dashboard?.history;
  const insights = dashboard?.insights;
  const trends = dashboard?.trends;
  const disease = dashboard?.disease;
  const yields = dashboard?.yields;
  const counts = history?.counts || {};
  const totalRecords = Object.values(counts).reduce((sum, value) => sum + (value || 0), 0);
  const latestEnvironment = history?.environment?.[0];
  const latestYield = history?.predictions?.find((item) => item.prediction_type === "yield");
  const weekly = trends?.weekly?.week_start || [];

  return (
    <div style={styles.page}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.title}>Farm Insights</h1>
          <p style={styles.subtitle}>
            A memory of your own farm: predictions, observations, weather, soil and harvests
            analysed together. Patterns shown here are observations, not guarantees.
          </p>
        </div>
        <div style={styles.headerActions}>
          {farms.length > 0 && (
            <select value={farmId || ""} onChange={handleFarmChange} style={styles.select}>
              {farms.map((farm) => (
                <option key={farm.id} value={farm.id}>{farm.farm_name}</option>
              ))}
            </select>
          )}
          <button onClick={() => loadDashboard(farmId)} disabled={!farmId || loading} style={styles.secondaryBtn}>
            {loading ? "Refreshing..." : "Refresh"}
          </button>
        </div>
      </div>

      {error && <div style={styles.errorBox}>{error}</div>}
      {notice && <div style={styles.noticeBox}>{notice}</div>}

      {farms.length === 0 ? (
        <div style={styles.card}>
          <h2 style={styles.sectionTitle}>Create your first farm profile</h2>
          <p style={styles.sectionSubtitle}>
            Farm history is private to your account. You can add more farms later.
          </p>
          <form onSubmit={handleCreateFarm} style={styles.formGrid}>
            <label style={styles.label}>Farm name<input required value={farmForm.farm_name} onChange={(e) => setFarmForm({ ...farmForm, farm_name: e.target.value })} style={styles.input} /></label>
            <label style={styles.label}>Location<input value={farmForm.location} onChange={(e) => setFarmForm({ ...farmForm, location: e.target.value })} style={styles.input} /></label>
            <label style={styles.label}>Crop type<input value={farmForm.crop_type} onChange={(e) => setFarmForm({ ...farmForm, crop_type: e.target.value })} style={styles.input} /></label>
            <label style={styles.label}>Farm size (acres)<input type="number" min="0" step="0.01" value={farmForm.farm_size} onChange={(e) => setFarmForm({ ...farmForm, farm_size: e.target.value })} style={styles.input} /></label>
            <button disabled={saving} style={styles.primaryBtn}>{saving ? "Saving..." : "Create farm"}</button>
          </form>
        </div>
      ) : !dashboard ? (
        <div style={styles.card}>{loading ? "Loading your farm history..." : "Select a farm to see its insights."}</div>
      ) : (
        <>
          <Section title="A. Personal Farm Overview" subtitle="A snapshot built only from records linked to this farm.">
            <div style={styles.statGrid}>
              <StatCard label="Farm" value={history.farm.farm_name} hint={`${history.farm.crop_type || "Crop not set"} · ${history.farm.location || "Location not set"}`} />
              <StatCard label="Recorded observations" value={totalRecords} hint={`${counts.observations || 0} notes · ${counts.environment_readings || 0} readings`} accent="#1E88A8" />
              <StatCard label="Disease detections" value={disease.disease_occurrences || 0} hint={`${disease.total_scans || 0} stored scans`} accent="#E07B00" />
              <StatCard label="Yield predictions" value={counts.predictions || 0} hint={`${counts.harvests || 0} actual harvests recorded`} accent="#7A3DB8" />
            </div>
            <div style={styles.overviewGrid}>
              <div style={styles.card}>
                <h3 style={styles.cardTitle}>Latest environmental readings</h3>
                {latestEnvironment ? (
                  <div style={styles.readingGrid}>
                    <span>Temperature: <strong>{formatNumber(latestEnvironment.temperature, " °C")}</strong></span>
                    <span>Humidity: <strong>{formatNumber(latestEnvironment.humidity, "%")}</strong></span>
                    <span>Rainfall: <strong>{formatNumber(latestEnvironment.rainfall, " mm")}</strong></span>
                    <span>Soil pH: <strong>{formatNumber(latestEnvironment.soil_ph)}</strong></span>
                    <span>Soil moisture: <strong>{formatNumber(latestEnvironment.soil_moisture, "%")}</strong></span>
                    <span>Recorded: <strong>{formatDate(latestEnvironment.recorded_at)}</strong></span>
                  </div>
                ) : (
                  <p style={styles.muted}>No environmental readings yet.</p>
                )}
              </div>
              <div style={styles.card}>
                <h3 style={styles.cardTitle}>Latest yield prediction</h3>
                {latestYield ? (
                  <div style={styles.readingGrid}>
                    <span>Result: <strong>{latestYield.predicted_result} kg/plant/week</strong></span>
                    <span>Date: <strong>{formatDate(latestYield.prediction_date)}</strong></span>
                    <span>Model: <strong>{latestYield.model_version || "not recorded"}</strong></span>
                  </div>
                ) : (
                  <p style={styles.muted}>No yield prediction linked to this farm yet.</p>
                )}
              </div>
            </div>
          </Section>

          <Section title="B. Farm History" subtitle="Stored records for disease scans, soil, weather and farmer notes.">
            <div style={styles.historyStack}>
              <div>
                <h3 style={styles.cardTitle}>Historical disease records</h3>
                <DataTable
                  headers={["Date", "Disease", "Confidence", "Model"]}
                  rows={disease.timeline.map((item) => [
                    formatDate(item.date),
                    item.disease,
                    formatNumber(item.confidence),
                    item.model_version || "—",
                  ])}
                />
              </div>
              <div>
                <h3 style={styles.cardTitle}>Previous soil measurements</h3>
                <DataTable
                  headers={["Date", "Soil pH", "Soil moisture", "Source"]}
                  rows={history.environment
                    .filter((item) => item.soil_ph !== null || item.soil_moisture !== null)
                    .map((item) => [
                      formatDate(item.recorded_at),
                      formatNumber(item.soil_ph),
                      formatNumber(item.soil_moisture, "%"),
                      item.source,
                    ])}
                />
              </div>
              <div>
                <h3 style={styles.cardTitle}>Weather history</h3>
                <DataTable
                  headers={["Date", "Temperature", "Humidity", "Rainfall"]}
                  rows={history.environment
                    .filter((item) => item.temperature !== null || item.humidity !== null || item.rainfall !== null)
                    .map((item) => [
                      formatDate(item.recorded_at),
                      formatNumber(item.temperature, " °C"),
                      formatNumber(item.humidity, "%"),
                      formatNumber(item.rainfall, " mm"),
                    ])}
                />
              </div>
              <div>
                <h3 style={styles.cardTitle}>Farmer observations</h3>
                <DataTable
                  headers={["Date", "Type", "Value", "Note", "Source"]}
                  rows={history.observations.map((item) => [
                    formatDate(item.observed_at),
                    item.observation_type,
                    item.observation_value || "—",
                    item.description || "—",
                    item.source,
                  ])}
                />
              </div>
            </div>
          </Section>

          <Section title="C. Environmental Trend Analysis" subtitle="Weekly averages from your own recorded readings. Empty periods are skipped.">
            <div style={styles.chartGrid}>
              <LineChart points={weekly} valueKey="temperature" color="#1E88A8" label="Temperature" unit=" °C" />
              <LineChart points={weekly} valueKey="humidity" color="#2E8B3D" label="Humidity" unit="%" />
              <LineChart points={weekly} valueKey="soil_moisture" color="#8D6E63" label="Soil moisture" unit="%" />
              <LineChart points={weekly} valueKey="rainfall" color="#5C6BC0" label="Rainfall" unit=" mm" />
            </div>
          </Section>

          <Section title="D. Disease History" subtitle="Frequency of stored disease labels. A scan is not a laboratory diagnosis.">
            <div style={styles.historyStack}>
              <div>
                <h3 style={styles.cardTitle}>Previously detected diseases</h3>
                {disease.frequency.length ? (
                  <div style={styles.frequencyList}>
                    {disease.frequency.map((item) => {
                      const max = Math.max(...disease.frequency.map((entry) => entry.count));
                      return (
                        <div key={item.disease} style={styles.frequencyRow}>
                          <span style={styles.frequencyLabel}>{item.disease}</span>
                          <div style={styles.frequencyTrack}>
                            <div style={{ ...styles.frequencyFill, width: `${Math.max(6, (item.count / max) * 100)}%` }} />
                          </div>
                          <span style={styles.frequencyCount}>{item.count} ({Math.round(item.share * 100)}%)</span>
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <div style={styles.emptyState}>No disease scans linked to this farm yet.</div>
                )}
              </div>
              <div>
                <h3 style={styles.cardTitle}>Historical comparison</h3>
                <p style={styles.muted}>
                  {disease.disease_occurrences
                    ? `${disease.disease_occurrences} disease observations among ${disease.total_scans} scans.`
                    : "Not enough disease observations for a comparison."}
                </p>
              </div>
            </div>
          </Section>

          <Section title="E. Yield History" subtitle="Stored predictions compared with farmer-reported harvests.">
            <div style={styles.statGrid}>
              <StatCard label="Predictions" value={yields.predictions.length} accent="#7A3DB8" />
              <StatCard label="Actual harvests" value={yields.harvests.length} accent="#2E8B3D" />
              <StatCard label="MAE" value={yields.evaluation.available ? formatNumber(yields.evaluation.mae, " kg") : "—"} hint={yields.evaluation.available ? `${yields.evaluation.sample_count} matched records` : "Insufficient comparable records"} accent="#E07B00" />
              <StatCard label="RMSE" value={yields.evaluation.available ? formatNumber(yields.evaluation.rmse, " kg") : "—"} hint={yields.evaluation.available ? "Farmer-reported comparison" : "Insufficient comparable records"} accent="#1E88A8" />
            </div>
            <div style={styles.historyStack}>
              <div>
                <h3 style={styles.cardTitle}>Predictions and actual harvest</h3>
                <DataTable
                  headers={["Date", "Predicted kg/plant/week", "Actual", "Scope", "Error"]}
                  rows={yields.comparisons.map((item) => [
                    formatDate(item.harvest_date),
                    formatNumber(item.predicted),
                    formatNumber(item.actual, ` ${item.unit}`),
                    item.scope,
                    item.comparable ? formatNumber(item.error, " kg") : "Not comparable",
                  ])}
                />
              </div>
              <div>
                <h3 style={styles.cardTitle}>All yield predictions</h3>
                <DataTable
                  headers={["Date", "Weekly estimate", "Monthly estimate", "Model"]}
                  rows={yields.predictions.map((item) => [
                    formatDate(item.date),
                    formatNumber(item.weekly, " kg"),
                    formatNumber(item.monthly, " kg"),
                    item.model_version || "—",
                  ])}
                />
              </div>
            </div>
          </Section>

          <Section title="F. Personalized AI Insights" subtitle="Each insight states what was observed, which records support it, and how certain its basis is.">
            {!insights.sufficient_data && <div style={styles.noticeBox}>{insights.insights[0]?.message}</div>}
            <div style={styles.insightGrid}>
              {insights.insights.map((insight, index) => <InsightCard key={index} insight={insight} />)}
            </div>
          </Section>

          <Section title="Record new farm history" subtitle="These entries become part of this farm's private memory.">
            <div style={styles.formStack}>
              <form onSubmit={(event) => handleAddRecord(event, "observation")} style={styles.card}>
                <h3 style={styles.cardTitle}>Farmer observation</h3>
                <div style={styles.formGrid}>
                  <label style={styles.label}>Type<input required value={observationForm.observation_type} onChange={(e) => setObservationForm({ ...observationForm, observation_type: e.target.value })} style={styles.input} /></label>
                  <label style={styles.label}>Value<input value={observationForm.observation_value} onChange={(e) => setObservationForm({ ...observationForm, observation_value: e.target.value })} style={styles.input} /></label>
                  <label style={styles.labelWide}>Description<textarea rows="2" value={observationForm.description} onChange={(e) => setObservationForm({ ...observationForm, description: e.target.value })} style={styles.input} /></label>
                  <button disabled={saving} style={styles.primaryBtn}>Save observation</button>
                </div>
              </form>
              <form onSubmit={(event) => handleAddRecord(event, "environment")} style={styles.card}>
                <h3 style={styles.cardTitle}>Environment reading</h3>
                <div style={styles.formGrid}>
                  <label style={styles.label}>Temperature °C<input type="number" step="0.1" value={environmentForm.temperature} onChange={(e) => setEnvironmentForm({ ...environmentForm, temperature: e.target.value })} style={styles.input} /></label>
                  <label style={styles.label}>Humidity %<input type="number" step="0.1" min="0" max="100" value={environmentForm.humidity} onChange={(e) => setEnvironmentForm({ ...environmentForm, humidity: e.target.value })} style={styles.input} /></label>
                  <label style={styles.label}>Rainfall mm<input type="number" step="0.1" min="0" value={environmentForm.rainfall} onChange={(e) => setEnvironmentForm({ ...environmentForm, rainfall: e.target.value })} style={styles.input} /></label>
                  <label style={styles.label}>Soil pH<input type="number" step="0.1" min="0" max="14" value={environmentForm.soil_ph} onChange={(e) => setEnvironmentForm({ ...environmentForm, soil_ph: e.target.value })} style={styles.input} /></label>
                  <label style={styles.label}>Soil moisture %<input type="number" step="0.1" min="0" max="100" value={environmentForm.soil_moisture} onChange={(e) => setEnvironmentForm({ ...environmentForm, soil_moisture: e.target.value })} style={styles.input} /></label>
                  <button disabled={saving} style={styles.primaryBtn}>Save reading</button>
                </div>
              </form>
              <form onSubmit={(event) => handleAddRecord(event, "harvest")} style={styles.card}>
                <h3 style={styles.cardTitle}>Actual harvest</h3>
                <div style={styles.formGrid}>
                  <label style={styles.label}>Quantity<input required type="number" step="0.001" min="0" value={harvestForm.harvest_quantity} onChange={(e) => setHarvestForm({ ...harvestForm, harvest_quantity: e.target.value })} style={styles.input} /></label>
                  <label style={styles.label}>Unit<select value={harvestForm.harvest_unit} onChange={(e) => setHarvestForm({ ...harvestForm, harvest_unit: e.target.value })} style={styles.input}><option value="kg">kg</option><option value="g">g</option><option value="tonne">tonne</option></select></label>
                  <label style={styles.label}>Scope<select value={harvestForm.harvest_scope} onChange={(e) => setHarvestForm({ ...harvestForm, harvest_scope: e.target.value })} style={styles.input}><option value="per_plant_week">Per plant / week</option><option value="per_plant_month">Per plant / month</option><option value="farm_total">Whole farm total</option></select></label>
                  <label style={styles.labelWide}>Farmer notes<textarea rows="2" value={harvestForm.farmer_notes} onChange={(e) => setHarvestForm({ ...harvestForm, farmer_notes: e.target.value })} style={styles.input} /></label>
                  <button disabled={saving} style={styles.primaryBtn}>Save harvest</button>
                </div>
              </form>
            </div>
          </Section>
        </>
      )}
    </div>
  );
}

const styles = {
  page: { maxWidth: 1240, margin: "0 auto", padding: "28px 22px 60px", color: "#111827" },
  header: { display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16, flexWrap: "wrap", marginBottom: 22 },
  title: { margin: 0, fontSize: 30, color: "#1E7A2E" },
  subtitle: { margin: "8px 0 0", maxWidth: 760, color: "#4b5563", lineHeight: 1.5 },
  headerActions: { display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap" },
  select: { padding: "9px 12px", borderRadius: 9, border: "1px solid #ddd", background: "#fff", minWidth: 180 },
  secondaryBtn: { padding: "9px 14px", borderRadius: 9, border: "1px solid #2E8B3D", background: "#fff", color: "#1E7A2E", cursor: "pointer", fontWeight: 700 },
  primaryBtn: { padding: "10px 16px", borderRadius: 9, border: "none", background: "#2E8B3D", color: "#fff", cursor: "pointer", fontWeight: 700 },
  errorBox: { background: "#fdf2f2", color: "#C0392B", border: "1px solid #f5c6c6", borderRadius: 10, padding: 12, marginBottom: 16 },
  noticeBox: { background: "#eef8f0", color: "#1E6A2C", border: "1px solid #cfe8d4", borderRadius: 10, padding: 12, marginBottom: 16 },
  section: { marginBottom: 30 },
  sectionHeader: { marginBottom: 14 },
  sectionTitle: { margin: 0, fontSize: 20, color: "#1E7A2E" },
  sectionSubtitle: { margin: "6px 0 0", color: "#6b7280", lineHeight: 1.5 },
  card: { background: "#fff", border: "1px solid #e5e7eb", borderRadius: 14, padding: 20, boxShadow: "0 2px 8px rgba(0,0,0,0.04)" },
  cardTitle: { margin: "0 0 12px", fontSize: 16, color: "#111827" },
  statGrid: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))", gap: 14, marginBottom: 16 },
  statCard: { background: "#fff", border: "1px solid #e5e7eb", borderTop: "4px solid", borderRadius: 14, padding: 16, boxShadow: "0 2px 8px rgba(0,0,0,0.04)" },
  statLabel: { fontSize: 12, color: "#6b7280", fontWeight: 700, textTransform: "uppercase", letterSpacing: 0.5 },
  statValue: { fontSize: 24, fontWeight: 800, marginTop: 8, wordBreak: "break-word" },
  statHint: { marginTop: 6, fontSize: 12, color: "#6b7280" },
  overviewGrid: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: 14 },
  readingGrid: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 8, fontSize: 14, color: "#4b5563" },
  historyStack: { display: "grid", gap: 16 },
  tableWrap: { overflowX: "auto", border: "1px solid #e5e7eb", borderRadius: 10 },
  table: { width: "100%", borderCollapse: "collapse", fontSize: 13, background: "#fff" },
  th: { textAlign: "left", padding: "10px 12px", background: "#f4f6f4", color: "#374151", fontWeight: 700, whiteSpace: "nowrap" },
  td: { padding: "10px 12px", borderTop: "1px solid #eef0ee", color: "#4b5563", verticalAlign: "top" },
  emptyState: { padding: 16, background: "#f9fafb", border: "1px dashed #d1d5db", borderRadius: 10, color: "#6b7280", fontSize: 14 },
  emptyChart: { display: "flex", alignItems: "center", justifyContent: "center", minHeight: 150, color: "#6b7280", fontSize: 13, background: "#f9fafb", borderRadius: 10 },
  chartGrid: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))", gap: 14 },
  chartCard: { background: "#fff", border: "1px solid #e5e7eb", borderRadius: 14, padding: 14, boxShadow: "0 2px 8px rgba(0,0,0,0.04)" },
  chartTitle: { fontWeight: 700, color: "#374151", marginBottom: 8 },
  chartSvg: { width: "100%", height: 130, overflow: "visible" },
  chartAxis: { stroke: "#d1d5db", strokeWidth: 1 },
  chartRange: { display: "flex", justifyContent: "space-between", fontSize: 12, color: "#6b7280" },
  frequencyList: { display: "grid", gap: 10 },
  frequencyRow: { display: "grid", gridTemplateColumns: "140px 1fr 120px", alignItems: "center", gap: 12 },
  frequencyLabel: { textTransform: "capitalize", fontWeight: 700, color: "#374151" },
  frequencyTrack: { height: 10, background: "#eef1ee", borderRadius: 999, overflow: "hidden" },
  frequencyFill: { height: "100%", background: "linear-gradient(90deg, #4CAF50, #2E8B3D)" },
  frequencyCount: { fontSize: 13, color: "#6b7280", textAlign: "right" },
  insightGrid: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(320px, 1fr))", gap: 14 },
  insightCard: { background: "#fff", border: "1px solid #e5e7eb", borderLeft: "4px solid #2E8B3D", borderRadius: 14, padding: 18, boxShadow: "0 2px 8px rgba(0,0,0,0.04)" },
  insightTop: { display: "flex", justifyContent: "space-between", gap: 10, alignItems: "flex-start", flexWrap: "wrap" },
  insightTitle: { margin: 0, fontSize: 16, color: "#111827" },
  basisPill: { background: "#eef8f0", color: "#1E6A2C", borderRadius: 999, padding: "4px 10px", fontSize: 11, fontWeight: 700 },
  insightMessage: { color: "#4b5563", lineHeight: 1.55, margin: "10px 0" },
  insightMeta: { fontSize: 13, color: "#374151", margin: "8px 0" },
  supportBox: { background: "#f9fafb", borderRadius: 9, padding: 10, marginTop: 8 },
  supportLabel: { fontSize: 11, fontWeight: 700, color: "#6b7280", textTransform: "uppercase" },
  supportList: { display: "flex", flexWrap: "wrap", gap: 6, marginTop: 6 },
  supportItem: { background: "#fff", border: "1px solid #e5e7eb", borderRadius: 999, padding: "3px 8px", fontSize: 11, color: "#4b5563" },
  caveat: { fontSize: 12, color: "#9a6700", background: "#fffbeb", borderRadius: 8, padding: 8, marginBottom: 0 },
  formStack: { display: "grid", gap: 16 },
  formGrid: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: 12, alignItems: "end" },
  formStackChild: { display: "grid", gap: 12 },
  label: { display: "grid", gap: 6, fontSize: 13, color: "#374151", fontWeight: 600 },
  labelWide: { display: "grid", gap: 6, fontSize: 13, color: "#374151", fontWeight: 600, gridColumn: "1 / -1" },
  input: { width: "100%", padding: "9px 10px", borderRadius: 9, border: "1px solid #ddd", fontSize: 14, fontFamily: "inherit", background: "#fff" },
  muted: { color: "#6b7280", fontSize: 14 },
};
