import { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { useAuth } from "./auth-context";

function IconLeaf({ size = 26 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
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

function IconArrow() {
  return (
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M5 12h14M13 6l6 6-6 6" />
    </svg>
  );
}

function IconScan() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2" />
      <path d="M7 12h10" />
    </svg>
  );
}

const STATS = [
  { value: "6", label: "Smart modules", icon: <IconGrid />, accent: "#15803d" },
  { value: "3", label: "Disease classes", icon: <IconLeaf size={20} />, accent: "#0ea5e9" },
  { value: "Live", label: "Weather data", icon: <IconCloud />, accent: "#f59e0b" },
  { value: "EN/KN/HI", label: "Assistant language", icon: <IconChat />, accent: "#8b5cf6" },
];

const FEATURES = [
  {
    to: "/farm-insights",
    title: "Farm Insights",
    desc: "Remember your farm's history and discover personal patterns in disease, soil, weather and yield records.",
    icon: <IconGrid />,
    accent: "#15803d",
    tag: "Farm memory",
  },
  {
    to: "/disease",
    title: "Disease Detection",
    desc: "Upload a jasmine leaf photo and get an instant AI diagnosis with treatment advice.",
    icon: <IconLeaf size={20} />,
    accent: "#16a34a",
    tag: "AI vision",
  },
  {
    to: "/weather-soil",
    title: "Weather & Soil Advisory",
    desc: "Live weather plus a disease-risk score from your location and soil readings.",
    icon: <IconCloud />,
    accent: "#0ea5e9",
    tag: "Live data",
  },
  {
    to: "/yield",
    title: "Yield Prediction",
    desc: "Estimate flower yield per plant by combining disease, weather and soil signals.",
    icon: <IconYield />,
    accent: "#f59e0b",
    tag: "Forecast",
  },
  {
    to: "/chatbot",
    title: "Chatbot Assistant",
    desc: "Ask cultivation questions in your language, with voice support and history.",
    icon: <IconChat />,
    accent: "#8b5cf6",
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
        background: hover
          ? `linear-gradient(155deg, ${feature.accent}12, #ffffff 58%)`
          : `linear-gradient(155deg, ${feature.accent}08, #ffffff 55%)`,
        transform: hover ? "translateY(-6px)" : "none",
        borderColor: hover ? feature.accent : "#e6ece7",
        boxShadow: hover
          ? `0 24px 44px -20px ${feature.accent}66, 0 6px 14px rgba(15,23,42,0.06)`
          : "0 1px 2px rgba(15,23,42,0.05)",
      }}
    >
      <span style={{ ...styles.cardAccent, background: `linear-gradient(90deg, ${feature.accent}, ${feature.accent}55)` }} />

      <span
        style={{
          ...styles.iconBadge,
          background: `linear-gradient(135deg, ${feature.accent}30, ${feature.accent}12)`,
          color: feature.accent,
          boxShadow: hover ? `0 10px 20px -10px ${feature.accent}` : "none",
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
        Open
        <span style={{ ...styles.cardArrow, transform: hover ? "translateX(4px)" : "none" }}>
          <IconArrow />
        </span>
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
        <span style={styles.heroGrid} />
        <span style={styles.blobA} />
        <span style={styles.blobB} />

        <div style={styles.heroContent}>
          <span style={styles.eyebrowPill}>
            <span style={styles.dot} />
            {greeting}
          </span>
          <h1 style={styles.heroTitle}>
            {greeting}, <span style={styles.heroName}>{firstName}</span>
          </h1>
          <p style={styles.heroText}>
            Detect leaf disease with visual AI evidence, check soil risk, forecast
            yield, and get guidance in your language — all in one place.
          </p>
          <div style={styles.ctaRow}>
            <Link to="/disease" style={styles.heroCta}>
              <IconScan />
              Scan a leaf
            </Link>
            <Link to="/farm-insights" style={styles.heroGhost}>
              Farm insights
            </Link>
          </div>
        </div>

        <div style={styles.heroVisual}>
          <div style={styles.visualGlow} />
          <div style={styles.visualRing} />
          <div style={styles.visualCore}>
            <IconLeaf size={66} />
          </div>
          <div style={{ ...styles.floatChip, top: "2%", left: "-4%" }}>
            <span style={styles.chipDot} /> 3 disease classes
          </div>
          <div style={{ ...styles.floatChip, bottom: "10%", right: "-6%" }}>
            <span style={{ ...styles.chipDot, background: "#38bdf8" }} /> Live weather
          </div>
          <div style={{ ...styles.floatChip, bottom: "-3%", left: "6%" }}>
            <span style={{ ...styles.chipDot, background: "#f59e0b" }} /> Yield ready
          </div>
        </div>
      </section>

      <div style={styles.statsRow}>
        {STATS.map((s) => (
          <div
            key={s.label}
            style={{
              ...styles.stat,
              background: `linear-gradient(150deg, ${s.accent}14, #ffffff 62%)`,
              borderColor: `${s.accent}33`,
            }}
          >
            <span style={{ ...styles.statIcon, color: s.accent, background: `${s.accent}18` }}>
              {s.icon}
            </span>
            <div>
              <div style={{ ...styles.statValue, color: s.accent }}>{s.value}</div>
              <div style={styles.statLabel}>{s.label}</div>
            </div>
          </div>
        ))}
      </div>

      <div style={styles.sectionHead}>
        <div>
          <h2 style={styles.sectionTitle}>Your tools</h2>
          <p style={styles.sectionSub}>Everything you need to keep your crop healthy.</p>
        </div>
      </div>

      <div style={styles.grid}>
        {FEATURES.map((f) => (
          <FeatureCard key={f.to} feature={f} />
        ))}
      </div>

      <section style={styles.banner}>
        <span style={styles.bannerGrid} />
        <div style={styles.bannerText}>
          <h2 style={styles.bannerTitle}>Spotted a problem? Scan it in seconds.</h2>
          <p style={styles.bannerSub}>Get an AI diagnosis with visual evidence and clear next steps.</p>
        </div>
        <Link to="/disease" style={styles.bannerCta}>
          Scan a leaf <IconArrow />
        </Link>
      </section>
    </div>
  );
}

const styles = {
  notice: {
    background: "#e8f6ea",
    border: "1px solid #b7dfbd",
    color: "#256b2f",
    borderRadius: 10,
    padding: "11px 15px",
    marginBottom: 18,
    fontSize: 14,
    fontWeight: 600,
  },
  page: {
    maxWidth: 1100,
    margin: "0 auto",
    padding: "34px 26px 64px",
    fontFamily: "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif",
    color: "#0f172a",
    textAlign: "left",
  },
  hero: {
    position: "relative",
    overflow: "hidden",
    display: "flex",
    flexWrap: "wrap",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 24,
    padding: "46px 44px",
    borderRadius: 26,
    background: "linear-gradient(125deg, #052e16 0%, #14532d 45%, #15803d 100%)",
    color: "#fff",
    boxShadow: "0 30px 60px -24px rgba(5,46,22,0.6)",
  },
  heroGrid: {
    position: "absolute",
    inset: 0,
    backgroundImage: "radial-gradient(rgba(255,255,255,0.10) 1px, transparent 1px)",
    backgroundSize: "24px 24px",
    maskImage: "radial-gradient(circle at 70% 40%, #000 0%, transparent 72%)",
    WebkitMaskImage: "radial-gradient(circle at 70% 40%, #000 0%, transparent 72%)",
  },
  blobA: {
    position: "absolute",
    top: -80,
    right: -60,
    width: 300,
    height: 300,
    borderRadius: "50%",
    background: "radial-gradient(circle, rgba(74,222,128,0.35), transparent 62%)",
  },
  blobB: {
    position: "absolute",
    bottom: -110,
    left: 60,
    width: 320,
    height: 320,
    borderRadius: "50%",
    background: "radial-gradient(circle, rgba(56,189,248,0.18), transparent 62%)",
  },
  heroContent: { position: "relative", zIndex: 2, maxWidth: 560, flex: "1 1 360px" },
  eyebrowPill: {
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    padding: "6px 13px",
    borderRadius: 999,
    background: "rgba(255,255,255,0.12)",
    border: "1px solid rgba(255,255,255,0.18)",
    fontSize: 12.5,
    fontWeight: 700,
    letterSpacing: 0.4,
    textTransform: "uppercase",
    color: "#d1fae5",
  },
  dot: {
    width: 7,
    height: 7,
    borderRadius: "50%",
    background: "#4ade80",
    boxShadow: "0 0 0 3px rgba(74,222,128,0.3)",
  },
  heroTitle: {
    margin: "18px 0 14px",
    fontSize: 42,
    lineHeight: 1.08,
    fontWeight: 800,
    letterSpacing: -1.2,
    color: "#fff",
  },
  heroName: { color: "#86efac" },
  heroText: {
    margin: 0,
    lineHeight: 1.6,
    fontSize: 15.5,
    color: "rgba(255,255,255,0.86)",
    maxWidth: "46ch",
  },
  ctaRow: { display: "flex", flexWrap: "wrap", gap: 12, marginTop: 26 },
  heroCta: {
    display: "inline-flex",
    alignItems: "center",
    gap: 9,
    padding: "12px 20px",
    borderRadius: 12,
    background: "linear-gradient(135deg, #bef264, #4ade80)",
    color: "#052e16",
    fontWeight: 800,
    fontSize: 14.5,
    textDecoration: "none",
    boxShadow: "0 14px 26px -10px rgba(74,222,128,0.7)",
    transition: "transform 0.15s ease, box-shadow 0.15s ease",
  },
  heroGhost: {
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    padding: "12px 20px",
    borderRadius: 12,
    background: "rgba(255,255,255,0.1)",
    border: "1px solid rgba(255,255,255,0.24)",
    color: "#fff",
    fontWeight: 700,
    fontSize: 14.5,
    textDecoration: "none",
    backdropFilter: "blur(6px)",
  },
  heroVisual: {
    position: "relative",
    zIndex: 2,
    flex: "0 1 340px",
    minWidth: 260,
    height: 300,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
  },
  visualGlow: {
    position: "absolute",
    width: 300,
    height: 300,
    borderRadius: "50%",
    background: "radial-gradient(circle, rgba(74,222,128,0.45), transparent 66%)",
    filter: "blur(8px)",
  },
  visualRing: {
    position: "absolute",
    width: 230,
    height: 230,
    borderRadius: "50%",
    border: "2px dashed rgba(134,239,172,0.5)",
    animation: "pv-spin 18s linear infinite",
  },
  visualCore: {
    position: "relative",
    width: 156,
    height: 156,
    borderRadius: "50%",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    color: "#052e16",
    background: "linear-gradient(145deg, rgba(255,255,255,0.96), rgba(190,242,100,0.85))",
    border: "1px solid rgba(255,255,255,0.75)",
    boxShadow: "0 26px 50px -18px rgba(0,0,0,0.55), inset 0 0 24px rgba(74,222,128,0.4)",
    backdropFilter: "blur(8px)",
    animation: "pv-float 5s ease-in-out infinite",
  },
  floatChip: {
    position: "absolute",
    display: "inline-flex",
    alignItems: "center",
    gap: 7,
    padding: "8px 13px",
    borderRadius: 999,
    background: "rgba(255,255,255,0.94)",
    color: "#0f172a",
    fontSize: 12,
    fontWeight: 700,
    boxShadow: "0 12px 26px -12px rgba(0,0,0,0.6)",
    whiteSpace: "nowrap",
  },
  chipDot: { width: 8, height: 8, borderRadius: "50%", background: "#16a34a" },
  statsRow: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
    gap: 16,
    marginTop: 26,
  },
  stat: {
    display: "flex",
    alignItems: "center",
    gap: 14,
    padding: "18px 20px",
    background: "#fff",
    border: "1px solid #e6ece7",
    borderRadius: 16,
    boxShadow: "0 1px 2px rgba(15,23,42,0.05)",
    transition: "transform 0.15s ease, box-shadow 0.15s ease",
  },
  statIcon: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: 46,
    height: 46,
    flexShrink: 0,
    borderRadius: 13,
  },
  statValue: { fontSize: 21, fontWeight: 800, lineHeight: 1.1 },
  statLabel: { fontSize: 12.5, color: "#64748b", marginTop: 2, fontWeight: 500 },
  sectionHead: {
    display: "flex",
    alignItems: "flex-end",
    justifyContent: "space-between",
    margin: "40px 0 18px",
  },
  sectionTitle: { margin: 0, fontSize: 23, color: "#0f172a", fontWeight: 800, letterSpacing: -0.4 },
  sectionSub: { margin: "4px 0 0", fontSize: 14, color: "#64748b" },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
    gap: 20,
  },
  card: {
    position: "relative",
    overflow: "hidden",
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-start",
    gap: 10,
    padding: "26px 24px 22px",
    background: "#fff",
    border: "1px solid #e6ece7",
    borderRadius: 18,
    textDecoration: "none",
    color: "inherit",
    transition: "transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease",
  },
  cardAccent: {
    position: "absolute",
    top: 0,
    left: 0,
    width: "100%",
    height: 4,
    opacity: 0.95,
  },
  iconBadge: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: 52,
    height: 52,
    borderRadius: 15,
  },
  tag: {
    position: "absolute",
    top: 20,
    right: 18,
    fontSize: 10.5,
    fontWeight: 800,
    textTransform: "uppercase",
    letterSpacing: 0.6,
    padding: "4px 10px",
    borderRadius: 999,
  },
  cardTitle: { margin: 0, fontSize: 18.5, color: "#0f172a", fontWeight: 800 },
  cardDesc: { margin: 0, fontSize: 14, lineHeight: 1.6, color: "#64748b" },
  cardLink: {
    marginTop: 6,
    fontSize: 14,
    fontWeight: 800,
    display: "inline-flex",
    alignItems: "center",
    gap: 6,
  },
  cardArrow: { display: "inline-flex", transition: "transform 0.18s ease" },
  banner: {
    position: "relative",
    overflow: "hidden",
    marginTop: 34,
    display: "flex",
    flexWrap: "wrap",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 20,
    padding: "30px 36px",
    borderRadius: 22,
    background: "linear-gradient(115deg, #0ea5e9 0%, #16a34a 55%, #84cc16 100%)",
    color: "#fff",
    boxShadow: "0 26px 50px -22px rgba(14,165,233,0.55)",
  },
  bannerGrid: {
    position: "absolute",
    inset: 0,
    backgroundImage: "radial-gradient(rgba(255,255,255,0.16) 1px, transparent 1px)",
    backgroundSize: "20px 20px",
    opacity: 0.6,
  },
  bannerText: { position: "relative", zIndex: 1, maxWidth: 560 },
  bannerTitle: { margin: 0, fontSize: 24, fontWeight: 800, color: "#fff", letterSpacing: -0.5 },
  bannerSub: { margin: "6px 0 0", fontSize: 14.5, color: "rgba(255,255,255,0.9)" },
  bannerCta: {
    position: "relative",
    zIndex: 1,
    display: "inline-flex",
    alignItems: "center",
    gap: 8,
    padding: "13px 22px",
    borderRadius: 12,
    background: "#fff",
    color: "#0f172a",
    fontWeight: 800,
    fontSize: 14.5,
    textDecoration: "none",
    boxShadow: "0 16px 30px -12px rgba(0,0,0,0.4)",
  },
};
