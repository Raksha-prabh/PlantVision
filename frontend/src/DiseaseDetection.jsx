import { useRef, useState, useEffect } from "react";
import { useAuth } from "./auth-context";
import { getSelectedFarmId } from "./farmApi";
import FarmFeedback from "./FarmFeedback";

const API_URL = "http://127.0.0.1:8000/api/disease/predict";

export default function DiseaseDetection() {
  const { token } = useAuth();
  const farmId = getSelectedFarmId();
  const [mode, setMode] = useState("upload");
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [cameraOn, setCameraOn] = useState(false);
  const [cameraError, setCameraError] = useState("");
  const videoRef = useRef(null);
  const streamRef = useRef(null);

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
      }
    };
  }, []);

  useEffect(() => {
    if (cameraOn && streamRef.current && videoRef.current) {
      const video = videoRef.current;
      video.srcObject = streamRef.current;
      video.play().catch(() => {});
    }
  }, [cameraOn]);

  function stopCamera() {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    setCameraOn(false);
  }

  async function startCamera() {
    setCameraError("");
    if (!navigator.mediaDevices?.getUserMedia) {
      setCameraError("Camera not supported in this browser. Use photo upload instead.");
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: "environment",
          width: { ideal: 1280 },
          height: { ideal: 720 },
        },
        audio: false,
      });
      streamRef.current = stream;
      setCameraOn(true);
    } catch {
      setCameraError(
        "Could not access the camera. Check permissions or use photo upload instead."
      );
    }
  }

  function switchMode(next) {
    setMode(next);
    setCameraError("");
    if (next === "upload") {
      stopCamera();
    } else {
      startCamera();
    }
  }

  function capture() {
    const video = videoRef.current;
    if (!video || !video.videoWidth) {
      setCameraError("Camera is not ready yet. Wait a moment and try again.");
      return;
    }
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0);
    canvas.toBlob((blob) => {
      if (!blob) return;
      const f = new File([blob], "leaf-scan.jpg", { type: "image/jpeg" });
      setFile(f);
      setPreview(URL.createObjectURL(f));
      setResult(null);
      setError("");
      stopCamera();
    }, "image/jpeg", 0.92);
  }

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
      setError("Please select or capture a leaf image first.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);
    if (farmId) formData.append("farm_id", String(farmId));
    formData.append("capture_source", mode === "camera" ? "camera" : "upload");

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: token ? { Authorization: `Bearer ${token}` } : {},
        body: formData,
      });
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
        Scan a fresh jasmine leaf with your camera or upload a photo to check for disease.
        Non-leaf images are rejected before analysis.
      </p>

      <div style={styles.toggle}>
        <button
          onClick={() => switchMode("camera")}
          style={{ ...styles.toggleBtn, ...(mode === "camera" ? styles.toggleActive : {}) }}
        >
          Scan with Camera
        </button>
        <button
          onClick={() => switchMode("upload")}
          style={{ ...styles.toggleBtn, ...(mode === "upload" ? styles.toggleActive : {}) }}
        >
          Upload a Photo
        </button>
      </div>

      {mode === "camera" ? (
        <div style={styles.card}>
          {cameraOn ? (
            <div style={styles.cameraWrap}>
              <div style={styles.scanOverlay}>
                <span style={styles.cornerTL} />
                <span style={styles.cornerTR} />
                <span style={styles.cornerBL} />
                <span style={styles.cornerBR} />
                <span style={styles.scanLine} />
              </div>
              <video
                ref={videoRef}
                playsInline
                muted
                autoPlay
                style={styles.video}
              />
            </div>
          ) : (
            <div style={styles.cameraPlaceholder}>
              {cameraError ? (
                <p style={styles.error}>{cameraError}</p>
              ) : (
                <p style={styles.hint}>Press start to open the camera.</p>
              )}
            </div>
          )}

          <div style={styles.cameraActions}>
            {cameraOn ? (
              <>
                <button onClick={capture} style={styles.button}>
                  Capture Leaf
                </button>
                <button onClick={stopCamera} style={styles.ghostBtn}>
                  Close Camera
                </button>
              </>
            ) : (
              <button onClick={startCamera} style={styles.button}>
                Start Camera
              </button>
            )}
          </div>

          {error && <p style={styles.error}>{error}</p>}
        </div>
      ) : (
        <div style={styles.card}>
          <input
            type="file"
            accept="image/*"
            onChange={handleFileChange}
            style={styles.fileInput}
          />
          {error && <p style={styles.error}>{error}</p>}
        </div>
      )}

      {preview && (
        <div style={styles.previewCard}>
          <img src={preview} alt="Leaf preview" style={styles.preview} />
          <div style={styles.previewActions}>
            <button
              onClick={handleAnalyze}
              disabled={loading}
              style={{
                ...styles.button,
                opacity: loading ? 0.6 : 1,
                cursor: loading ? "not-allowed" : "pointer",
              }}
            >
              {loading ? "Analyzing..." : "Analyze Leaf"}
            </button>
            <button
              onClick={() => {
                setFile(null);
                setPreview(null);
                setResult(null);
                setError("");
              }}
              style={styles.ghostBtn}
            >
              Clear
            </button>
          </div>
        </div>
      )}

      {result && (
        <div
          style={{
            ...styles.resultCard,
            borderLeft: `6px solid ${isHealthy ? "#2E8B3D" : "#E07B00"}`,
          }}
        >
          <h2 style={styles.resultTitle}>{result.recommendation.status}</h2>

          <p style={styles.resultRow}>
            <strong>Detected:</strong> {result.disease}
          </p>
          <p style={styles.resultRow}>
            <strong>Confidence:</strong>{" "}
            {(result.confidence * 100).toFixed(1)}%
          </p>

          {result.warning && <div style={styles.warning}>{result.warning}</div>}

          {result.explanation?.available && (
            <div style={styles.explainBox}>
              <div style={styles.explainHeading}>
                <span style={styles.explainBadge}>Grad-CAM</span>
                <strong>Where the AI looked</strong>
              </div>
              <div style={styles.explainImages}>
                <figure style={styles.figure}>
                  <img src={preview} alt="Scanned leaf" style={styles.explainImg} />
                  <figcaption style={styles.caption}>Original scan</figcaption>
                </figure>
                <figure style={styles.figure}>
                  <img
                    src={result.explanation.heatmap}
                    alt="Grad-CAM attention overlay"
                    style={styles.explainImg}
                  />
                  <figcaption style={styles.caption}>AI attention overlay</figcaption>
                </figure>
              </div>
              <div style={styles.legendBar} />
              <div style={styles.legendLabels}>
                <span>Low attention</span>
                <span>High attention</span>
              </div>
              <p style={styles.explainNote}>
                Suspected affected area:{" "}
                <strong>{result.explanation.affected_area_pct}%</strong> of the leaf.
                Highlighted by <code>{result.explanation.focused_layer}</code> from the
                classifier - this is an AI estimate, not a lab measurement.
              </p>
            </div>
          )}

          <div style={styles.divider} />

          <p style={styles.resultRow}>
            <strong>Advice:</strong> {result.recommendation.advice}
          </p>
          <p style={styles.resultRow}>
            <strong>Fertilizer / Treatment:</strong>{" "}
            {result.recommendation.fertilizer}
          </p>


          <FarmFeedback
            predictionId={result.farm_record_id}
            predictionType="disease"
            suggestedResult={result.disease}
          />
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
    textAlign: "left",
  },
  title: { fontSize: 28, margin: "0 0 6px", fontWeight: 800 },
  subtitle: { color: "#6b7280", marginTop: 0, marginBottom: 22 },
  toggle: {
    display: "inline-flex",
    gap: 4,
    padding: 4,
    background: "#e9eee9",
    borderRadius: 10,
    marginBottom: 18,
  },
  toggleBtn: {
    padding: "9px 16px",
    border: "none",
    borderRadius: 8,
    background: "transparent",
    fontSize: 14,
    fontWeight: 600,
    color: "#4b5563",
    cursor: "pointer",
  },
  toggleActive: {
    background: "#fff",
    color: "#2E8B3D",
    boxShadow: "0 2px 6px rgba(0,0,0,0.08)",
  },
  card: {
    border: "1px solid #e5e7eb",
    borderRadius: 14,
    padding: 20,
    background: "#fff",
  },
  fileInput: { display: "block", margin: "4px 0" },
  cameraWrap: {
    position: "relative",
    borderRadius: 10,
    overflow: "hidden",
    background: "#0b0f0c",
    marginBottom: 16,
  },
  video: { display: "block", width: "100%", maxHeight: 420, objectFit: "cover" },
  scanOverlay: { position: "absolute", inset: 0, pointerEvents: "none" },
  cornerTL: {
    position: "absolute",
    top: 18,
    left: 18,
    width: 34,
    height: 34,
    borderTop: "3px solid #4CAF50",
    borderLeft: "3px solid #4CAF50",
    borderTopLeftRadius: 10,
  },
  cornerTR: {
    position: "absolute",
    top: 18,
    right: 18,
    width: 34,
    height: 34,
    borderTop: "3px solid #4CAF50",
    borderRight: "3px solid #4CAF50",
    borderTopRightRadius: 10,
  },
  cornerBL: {
    position: "absolute",
    bottom: 18,
    left: 18,
    width: 34,
    height: 34,
    borderBottom: "3px solid #4CAF50",
    borderLeft: "3px solid #4CAF50",
    borderBottomLeftRadius: 10,
  },
  cornerBR: {
    position: "absolute",
    bottom: 18,
    right: 18,
    width: 34,
    height: 34,
    borderBottom: "3px solid #4CAF50",
    borderRight: "3px solid #4CAF50",
    borderBottomRightRadius: 10,
  },
  scanLine: {
    position: "absolute",
    left: "6%",
    right: "6%",
    top: "34%",
    height: 2,
    background: "linear-gradient(90deg, transparent, #4CAF50, transparent)",
    boxShadow: "0 0 8px rgba(76,175,80,0.8)",
    animation: "pv-scan 2.2s ease-in-out infinite",
  },
  cameraPlaceholder: {
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    minHeight: 200,
    borderRadius: 10,
    background: "#f3f5f3",
    marginBottom: 16,
  },
  hint: { color: "#6b7280", textAlign: "center" },
  cameraActions: { display: "flex", gap: 10 },
  previewCard: {
    marginTop: 18,
    border: "1px solid #e5e7eb",
    borderRadius: 14,
    padding: 16,
    background: "#fff",
  },
  preview: {
    width: "100%",
    maxHeight: 320,
    objectFit: "contain",
    borderRadius: 10,
    marginBottom: 14,
    background: "#f5f5f5",
  },
  previewActions: { display: "flex", gap: 10, marginTop: 12 },
  saveRow: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    fontSize: 14,
    color: "#555",
    marginBottom: 12,
  },
  savedNote: {
    margin: "10px 0",
    padding: "10px 12px",
    borderRadius: 8,
    background: "#e8f6ea",
    color: "#1e7a2e",
    fontSize: 14,
  },
  button: {
    flex: 1,
    padding: "12px 16px",
    fontSize: 16,
    fontWeight: 600,
    color: "#fff",
    background: "#2E8B3D",
    border: "none",
    borderRadius: 8,
  },
  ghostBtn: {
    padding: "12px 16px",
    fontSize: 15,
    fontWeight: 600,
    color: "#4b5563",
    background: "#f3f5f3",
    border: "none",
    borderRadius: 8,
    cursor: "pointer",
  },
  error: { color: "#c0392b", marginTop: 12, marginBottom: 0 },
  resultCard: {
    marginTop: 24,
    border: "1px solid #e5e7eb",
    borderRadius: 14,
    padding: 20,
    background: "#fff",
  },
  resultTitle: { marginTop: 0, marginBottom: 12, fontSize: 20, color: "#1a1a1a" },
  resultRow: { margin: "8px 0", lineHeight: 1.5 },
  divider: { height: 1, background: "#eee", margin: "16px 0" },
  details: { marginTop: 16 },
  summary: { cursor: "pointer", color: "#555" },
  scoreList: { marginTop: 8, paddingLeft: 20, color: "#555" },
  warning: {
    marginTop: 14,
    padding: "10px 12px",
    borderRadius: 9,
    background: "#fff6df",
    color: "#8a5a00",
    fontSize: 12.5,
    lineHeight: 1.5,
  },
  explainBox: {
    marginTop: 18,
    padding: 14,
    borderRadius: 12,
    border: "1px solid #dbe7dc",
    background: "#fbfdfb",
  },
  explainHeading: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    fontSize: 14,
    color: "#1f2937",
    marginBottom: 12,
  },
  explainBadge: {
    padding: "3px 8px",
    borderRadius: 999,
    background: "#e4f3e7",
    color: "#1E7A2E",
    fontSize: 10,
    fontWeight: 800,
    letterSpacing: 0.6,
  },
  explainImages: { display: "flex", gap: 10 },
  figure: { flex: 1, margin: 0, minWidth: 0 },
  explainImg: {
    width: "100%",
    aspectRatio: "1 / 1",
    objectFit: "cover",
    borderRadius: 8,
    display: "block",
  },
  caption: { marginTop: 5, fontSize: 11.5, textAlign: "center", color: "#6b7280" },
  legendBar: {
    height: 7,
    marginTop: 12,
    borderRadius: 999,
    background: "linear-gradient(90deg, #00007f, #0080ff, #00ff80, #ffff00, #ff8000, #ff0000)",
  },
  legendLabels: {
    display: "flex",
    justifyContent: "space-between",
    marginTop: 4,
    fontSize: 10.5,
    color: "#6b7280",
  },
  explainNote: { margin: "10px 0 0", fontSize: 12.5, lineHeight: 1.5, color: "#4b5563" },
};
