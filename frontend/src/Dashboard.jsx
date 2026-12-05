import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { useAuth } from "./auth-context";

function IconLeaf() {
  return (
    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M11 20A7 7 0 0 1 4 13c0-6 6-9 16-9 0 10-3 16-9 16Z" />
      <path d="M4 21c2-6 6-9 12-11" />
    </svg>
  );
}

function IconCloud() {
  return (
    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M17.5 19a4.5 4.5 0 0 0 0-9 6 6 0 0 0-11.6-1.5A4 4 0 0 0 6.5 19Z" />
      <path d="M12 13v6" />
      <path d="m9.5 16.5 2.5 2.5 2.5-2.5" />
    </svg>
  );
}

function IconYield() {
  return (
    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 3v18h18" />
      <path d="m7 14 3-3 3 3 5-6" />
      <path d="M18 8h2v2" />
    </svg>
  );
}

function IconChat() {
  return (
    <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2Z" />
      <path d="M8 9h.01M12 9h.01M16 9h.01" />
    </svg>
  );
}

function IconGrid() {
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="7" height="7" rx="1.5" />
      <rect x="14" y="3" width="7" height="7" rx="1.5" />
      <rect x="3" y="14" width="7" height="7" rx="1.5" />
      <rect x="14" y="14" width="7" height="7" rx="1.5" />
    </svg>
  );
}

const STATS = [
  { value: "6", label: "Smart modules", icon: <IconGrid />, accent: "#2E8B3D" },
  { value: "3", label: "Disease classes", icon: <IconLeaf />, accent: "#1E88A8" },
  { value: "Live", label: "Weather data", icon: <IconCloud />, accent: "#E07B00" },
  { value: "EN/KN/HI", label: "Assistant language", icon: <IconChat />, accent: "#7A3DB8" },
];

const FEATURES = [
  {
    to: "/farm-insights",
    title: "Farm Insights",
    desc: "Remember your farm's history and discover personal patterns in disease, soil, weather and yield records.",
    icon: <IconGrid />,
    accent: "#1E6A2C",
    tag: "Farm memory",
  },
  {
    to: "/disease",
    title: "Disease Detection",
    desc: "Upload a jasmine leaf photo and get an instant AI diagnosis with treatment advice.",
    icon: <IconLeaf />,
    accent: "#2E8B3D",
    tag: "AI vision",
  },
  {
    to: "/weather-soil",
    title: "Weather & Soil Advisory",
    desc: "Live weather plus a disease-risk score from your location and soil readings.",
    icon: <IconCloud />,
    accent: "#1E88A8",
    tag: "Live data",
  },
  {
    to: "/yield",
    title: "Yield Prediction",
    desc: "Estimate flower yield per plant by combining disease, weather and soil signals.",
    icon: <IconYield />,
    accent: "#E07B00",
    tag: "Forecast",
  },
  {
    to: "/chatbot",
    title: "Chatbot Assistant",
    desc: "Ask cultivation questions in your language, with voice support and history.",
    icon: <IconChat />,
    accent: "#7A3DB8",
    tag: "24/7 help",
  },
];

function FeatureCard({ feature }) {
  const [hover, setHover] = useState(false);
  return (
    <Link
      to={feature.to}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
      style={{
        ...styles.card,
        transform: hover ? "translateY(-4px)" : "none",
        borderColor: hover ? feature.accent : "#e5e7eb",
        boxShadow: hover ? "0 14px 28px rgba(0,0,0,0.10)" : "0 1px 3px rgba(0,0,0,0.06)",
      }}
    >
      <span style={{ ...styles.cardAccent, background: feature.accent }} />

      <span
        style={{
          ...styles.iconBadge,
          background: `linear-gradient(135deg, ${feature.accent}26, ${feature.accent}0d)`,
          color: feature.accent,
        }}
      >
        {feature.icon}
      </span>

      <span style={{ ...styles.tag, color: feature.accent, background: `${feature.accent}14` }}>
        {feature.tag}
      </span>

      <h3 style={styles.cardTitle}>{feature.title}</h3>
      <p style={styles.cardDesc}>{feature.desc}</p>

      <span style={{ ...styles.cardLink, color: feature.accent }}>
        Open {"\u2192"}
      </span>
    </Link>
  );
}

export default function Dashboard() {
  const { user } = useAuth();
  const notice = useLocation().state?.notice;
  const firstName = (user?.full_name || "there").split(" ")[0];
  const hour = new Date().getHours();
  const greeting =
    hour < 12 ? "Good morning" : hour < 17 ? "Good afternoon" : "Good evening";

  return (
    <div style={styles.page}>
      {notice && <div style={styles.notice}>{notice}</div>}
      <section style={styles.hero}>
        <span style={styles.blobA} />
        <span style={styles.blobB} />
        <span style={styles.blobC} />

        <div style={styles.heroContent}>
          <p style={styles.heroEyebrow}>Plant Cultivation assistance</p>
          <h1 style={styles.heroTitle}>{greeting}, {firstName}</h1>
          <p style={styles.heroText}>
            Detect disease with visual AI evidence, check soil risk, predict yield,
            and get guidance anytime.
          </p>
          <Link to="/disease" style={styles.heroCta}>
            Scan a leaf {"\u2192"}
          </Link>
        </div>

        <div style={styles.heroBadge}>
          <span style={styles.dot} />
          All systems ready
        </div>
      </section>

      <div style={styles.statsRow}>
        {STATS.map((s) => (
          <div key={s.label} style={styles.stat}>
            <span style={{ ...styles.statIcon, color: s.accent, background: `${s.accent}14` }}>
              {s.icon}
            </span>
            <div>
              <div style={{ ...styles.statValue, color: s.accent }}>{s.value}</div>
              <div style={styles.statLabel}>{s.label}</div>
            </div>
          </div>
        ))}
      </div>

      <h2 style={styles.sectionTitle}>Your tools</h2>
      <div style={styles.grid}>
        {FEATURES.map((f) => (
          <FeatureCard key={f.to} feature={f} />
        ))}
      </div>
    </div>
  );
}

const styles = {
  notice: {
    background: "#e8f6ea",
    border: "1px solid #b7dfbd",
    color: "#256b2f",
    borderRadius: 8,
    padding: "10px 14px",
    marginBottom: 18,
    fontSize: 14,
    fontWeight: 600,
  },
  page: {
    maxWidth: 1060,
    margin: "0 auto",
    padding: "32px 24px 56px",
    fontFamily: "system-ui, -apple-system, sans-serif",
    color: "#1a1a1a",
    textAlign: "left",
  },
  hero: {
    position: "relative",
    overflow: "hidden",
    display: "flex",
    flexWrap: "wrap",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 16,
    padding: "38px 36px",
    borderRadius: 20,
    background: "linear-gradient(120deg, #1E6A2C 0%, #2E8B3D 55%, #4CAF50 100%)",
    color: "#fff",
    boxShadow: "0 16px 36px rgba(46,139,61,0.28)",
  },
  blobA: {
    position: "absolute",
    top: -60,
    right: -40,
    width: 220,
    height: 220,
    borderRadius: "50%",
    background: "radial-gradient(circle, rgba(255,255,255,0.22), transparent 65%)",
  },
  blobB: {
    position: "absolute",
    bottom: -80,
    left: 90,
    width: 260,
    height: 260,
    borderRadius: "50%",
    background: "radial-gradient(circle, rgba(185,246,202,0.15), transparent 65%)",
  },
  blobC: {
    position: "absolute",
    top: 18,
    left: "46%",
    width: 90,
    height: 90,
    borderRadius: "50%",
    background: "radial-gradient(circle, rgba(255,255,255,0.12), transparent 65%)",
  },
  heroContent: { position: "relative", zIndex: 1, maxWidth: 600 },
  heroEyebrow: {
    margin: 0,
    textTransform: "uppercase",
    letterSpacing: 2,
    fontSize: 12,
    fontWeight: 700,
    opacity: 0.85,
  },
  heroTitle: { margin: "10px 0 10px", fontSize: 34, lineHeight: 1.15, color: "#fff" },
  heroText: { margin: 0, lineHeight: 1.55, opacity: 0.94 },
  heroCta: {
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    marginTop: 22,
    padding: "11px 18px",
    borderRadius: 10,
    background: "#fff",
    color: "#1E6A2C",
    fontWeight: 700,
    fontSize: 14.5,
    textDecoration: "none",
    boxShadow: "0 6px 16px rgba(0,0,0,0.15)",
    transition: "transform 0.15s ease",
  },
  heroBadge: {
    position: "relative",
    zIndex: 1,
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    padding: "9px 15px",
    borderRadius: 999,
    background: "rgba(255,255,255,0.16)",
    fontSize: 13,
    fontWeight: 600,
    whiteSpace: "nowrap",
    backdropFilter: "blur(4px)",
  },
  dot: {
    width: 8,
    height: 8,
    borderRadius: "50%",
    background: "#B9F6CA",
    boxShadow: "0 0 0 3px rgba(185,246,202,0.35)",
  },
  statsRow: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))",
    gap: 16,
    marginTop: 24,
  },
  stat: {
    display: "flex",
    alignItems: "center",
    gap: 14,
    padding: "16px 18px",
    background: "#fff",
    border: "1px solid #e8ebe8",
    borderRadius: 14,
    boxShadow: "0 2px 8px rgba(0,0,0,0.04)",
  },
  statIcon: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: 42,
    height: 42,
    flexShrink: 0,
    borderRadius: 11,
  },
  statValue: { fontSize: 20, fontWeight: 800, lineHeight: 1.1 },
  statLabel: { fontSize: 12.5, color: "#6b7280", marginTop: 2 },
  sectionTitle: { margin: "34px 0 16px", fontSize: 21, color: "#111827", fontWeight: 800 },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
    gap: 20,
  },
  card: {
    position: "relative",
    overflow: "hidden",
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-start",
    gap: 10,
    padding: "24px 22px 20px",
    background: "#fff",
    border: "1px solid #e8ebe8",
    borderRadius: 16,
    textDecoration: "none",
    color: "inherit",
    transition: "transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease",
  },
  cardAccent: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    height: 4,
    opacity: 0.9,
  },
  iconBadge: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: 50,
    height: 50,
    borderRadius: 14,
  },
  tag: {
    position: "absolute",
    top: 18,
    right: 16,
    fontSize: 10.5,
    fontWeight: 700,
    textTransform: "uppercase",
    letterSpacing: 0.6,
    padding: "3px 9px",
    borderRadius: 999,
  },
  cardTitle: { margin: 0, fontSize: 18, color: "#111827", fontWeight: 700 },
  cardDesc: { margin: 0, fontSize: 14, lineHeight: 1.55, color: "#6b7280" },
  cardLink: { marginTop: 4, fontSize: 14, fontWeight: 700 },
};
