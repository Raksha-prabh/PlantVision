import { useState, useEffect } from "react";
import { BrowserRouter, Routes, Route, NavLink, Navigate, useNavigate } from "react-router-dom";
import { AuthProvider } from "./AuthContext";
import { useAuth } from "./auth-context";
import Dashboard from "./Dashboard";
import FarmInsights from "./FarmInsights";
import DiseaseDetection from "./DiseaseDetection";
import WeatherSoilAdvisory from "./WeatherSoilAdvisory";
import YieldPrediction from "./YieldPrediction";
import Login from "./Login";
import Register from "./Register";
import Chatbot from "./Chatbot";

function Svg({ children }) {
  return (
    <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      {children}
    </svg>
  );
}

const BrandMark = () => (
  <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M11 20A7 7 0 0 1 4 13c0-6 6-9 16-9 0 10-3 16-9 16Z" />
    <path d="M4 21c2-6 6-9 12-11" />
  </svg>
);

const NAV_ITEMS = [
  {
    to: "/",
    end: true,
    label: "Dashboard",
    icon: (
      <Svg>
        <rect x="3" y="3" width="7" height="9" rx="1.5" />
        <rect x="14" y="3" width="7" height="5" rx="1.5" />
        <rect x="14" y="12" width="7" height="9" rx="1.5" />
        <rect x="3" y="16" width="7" height="5" rx="1.5" />
      </Svg>
    ),
  },
  {
    to: "/farm-insights",
    label: "Farm Insights",
    icon: (
      <Svg>
        <path d="M3 3v18h18" />
        <path d="M7 15l3-4 3 3 5-7" />
        <circle cx="18" cy="7" r="1.5" />
      </Svg>
    ),
  },
  {
    to: "/disease",
    label: "Disease Detection",
    icon: (
      <Svg>
        <path d="M11 20A7 7 0 0 1 4 13c0-6 6-9 16-9 0 10-3 16-9 16Z" />
        <path d="M4 21c2-6 6-9 12-11" />
      </Svg>
    ),
  },
  {
    to: "/weather-soil",
    label: "Weather & Soil",
    icon: (
      <Svg>
        <circle cx="12" cy="12" r="4" />
        <path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M19 5l-1.5 1.5M6.5 17.5 5 19" />
      </Svg>
    ),
  },
  {
    to: "/yield",
    label: "Yield Prediction",
    icon: (
      <Svg>
        <path d="M3 3v18h18" />
        <path d="m7 14 3-3 3 3 5-6" />
      </Svg>
    ),
  },
  {
    to: "/chatbot",
    label: "Chatbot Assistant",
    icon: (
      <Svg>
        <path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2Z" />
      </Svg>
    ),
  },
];

function useMediaQuery(query) {
  const [matches, setMatches] = useState(() => window.matchMedia(query).matches);
  useEffect(() => {
    const mq = window.matchMedia(query);
    const handler = (e) => setMatches(e.matches);
    mq.addEventListener("change", handler);
    return () => mq.removeEventListener("change", handler);
  }, [query]);
  return matches;
}

function Sidebar({ onNavigate }) {
  const { isLoggedIn, user, logout } = useAuth();
  const navigate = useNavigate();

  const linkStyle = ({ isActive }) => ({
    display: "flex",
    alignItems: "center",
    gap: 12,
    padding: "11px 14px",
    margin: "3px 12px",
    borderRadius: 10,
    fontSize: 14.5,
    textDecoration: "none",
    color: isActive ? "#ffffff" : "rgba(255,255,255,0.72)",
    fontWeight: isActive ? 700 : 500,
    background: isActive
      ? "linear-gradient(90deg, rgba(255,255,255,0.20), rgba(255,255,255,0.04))"
      : "transparent",
    boxShadow: isActive ? "inset 3px 0 0 #4ade80" : "none",
    transition: "background 0.15s ease, color 0.15s ease",
  });

  function handleLogout() {
    onNavigate?.();
    logout();
    navigate("/login");
  }

  const initials = (user?.full_name || "?")
    .split(" ")
    .map((w) => w[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();

  return (
    <aside style={styles.sidebar}>
      <div style={styles.brand}>
        <span style={styles.brandMark}><BrandMark /></span>
        <span>
          Plant<span style={{ color: "#ffffff" }}>Vision</span>
        </span>
      </div>

      <div style={styles.navLabel}>Menu</div>
      <nav style={styles.nav}>
        {NAV_ITEMS.map((item) => (
          <NavLink key={item.to} to={item.to} end={item.end} style={linkStyle} onClick={onNavigate}>
            {item.icon}
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div style={styles.sidebarFooter}>
        {isLoggedIn ? (
          <div style={styles.userRow}>
            <span style={styles.avatar}>{initials}</span>
            <div style={styles.userMeta}>
              <div style={styles.userName}>{user?.full_name}</div>
              <button onClick={handleLogout} style={styles.logoutBtn}>Log out</button>
            </div>
          </div>
        ) : (
          <NavLink to="/login" style={{ color: "#86efac", textDecoration: "none", fontWeight: 600 }}>
            Log In
          </NavLink>
        )}
      </div>
    </aside>
  );
}

function ProtectedRoute({ children }) {
  const { isLoggedIn } = useAuth();
  return isLoggedIn ? children : <Navigate to="/login" replace />;
}

function AppRoutes() {
  const isMobile = useMediaQuery("(max-width: 860px)");
  const [menuOpen, setMenuOpen] = useState(false);
  const closeMenu = () => setMenuOpen(false);

  return (
    <div style={{ ...styles.layout, flexDirection: isMobile ? "column" : "row" }}>
      {isMobile ? (
        <header style={styles.mobileBar}>
          <button
            onClick={() => setMenuOpen(true)}
            style={styles.hamburger}
            aria-label="Open menu"
          >
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
              <path d="M3 6h18M3 12h18M3 18h18" />
            </svg>
          </button>
          <span style={styles.mobileBrand}><BrandMark /></span>
        </header>
      ) : (
        <Sidebar />
      )}

      {isMobile && (
        <>
          <div
            onClick={closeMenu}
            style={{
              ...styles.backdrop,
              opacity: menuOpen ? 1 : 0,
              pointerEvents: menuOpen ? "auto" : "none",
            }}
          />
          <div
            style={{
              ...styles.menuDrawer,
              transform: menuOpen ? "translateX(0)" : "translateX(-105%)",
            }}
          >
            <button onClick={closeMenu} style={styles.drawerClose} aria-label="Close menu">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round">
                <path d="M18 6 6 18M6 6l12 12" />
              </svg>
            </button>
            <Sidebar onNavigate={closeMenu} />
          </div>
        </>
      )}

      <main style={styles.main}>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
          <Route path="/farm-insights" element={<ProtectedRoute><FarmInsights /></ProtectedRoute>} />
          <Route path="/disease" element={<ProtectedRoute><DiseaseDetection /></ProtectedRoute>} />
          <Route path="/weather-soil" element={<ProtectedRoute><WeatherSoilAdvisory /></ProtectedRoute>} />
          <Route path="/yield" element={<ProtectedRoute><YieldPrediction /></ProtectedRoute>} />
          <Route path="/chatbot" element={<ProtectedRoute><Chatbot /></ProtectedRoute>} />
        </Routes>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  );
}

const styles = {
  layout: {
    display: "flex",
    flex: 1,
    minHeight: 0,
    textAlign: "left",
    fontFamily: "'Plus Jakarta Sans', system-ui, -apple-system, sans-serif",
  },
  sidebar: {
    width: 252,
    flexShrink: 0,
    display: "flex",
    flexDirection: "column",
    background: "linear-gradient(180deg, #0f3d24 0%, #0b2e1b 100%)",
    borderRight: "1px solid rgba(255,255,255,0.06)",
    padding: "22px 0 16px",
    boxShadow: "4px 0 24px rgba(8,30,18,0.18)",
  },
  brand: {
    display: "flex",
    alignItems: "center",
    gap: 11,
    padding: "0 22px 22px",
    fontSize: 21,
    fontWeight: 800,
    letterSpacing: -0.4,
    color: "#86efac",
  },
  brandMark: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: 36,
    height: 36,
    borderRadius: 11,
    color: "#0b2e1b",
    background: "linear-gradient(135deg, #86efac, #22c55e)",
    boxShadow: "0 8px 18px rgba(34,197,94,0.4)",
  },
  navLabel: {
    padding: "0 24px 8px",
    fontSize: 11,
    fontWeight: 700,
    letterSpacing: 1.2,
    textTransform: "uppercase",
    color: "rgba(255,255,255,0.4)",
  },
  nav: { display: "flex", flexDirection: "column", flex: 1 },
  sidebarFooter: {
    marginTop: "auto",
    margin: "0 12px",
    padding: "14px 10px 0",
    borderTop: "1px solid rgba(255,255,255,0.1)",
    fontSize: 14,
    color: "rgba(255,255,255,0.7)",
  },
  userRow: { display: "flex", alignItems: "center", gap: 10 },
  avatar: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: 38,
    height: 38,
    flexShrink: 0,
    borderRadius: "50%",
    background: "linear-gradient(135deg, #22c55e, #4ade80)",
    color: "#0b2e1b",
    fontSize: 14,
    fontWeight: 800,
  },
  userMeta: { display: "flex", flexDirection: "column", minWidth: 0 },
  userName: {
    fontWeight: 600,
    color: "#f1f5f3",
    whiteSpace: "nowrap",
    overflow: "hidden",
    textOverflow: "ellipsis",
  },
  logoutBtn: {
    border: "none",
    background: "none",
    padding: "2px 0 0",
    color: "#fca5a5",
    cursor: "pointer",
    fontSize: 13,
    textAlign: "left",
  },
  main: { flex: 1, minWidth: 0, overflowX: "hidden" },
  mobileBar: {
    display: "flex",
    alignItems: "center",
    gap: 14,
    padding: "12px 16px",
    background: "#ffffff",
    borderBottom: "1px solid #e8ebe8",
  },
  hamburger: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: 40,
    height: 40,
    border: "none",
    borderRadius: 10,
    background: "rgba(46,139,61,0.10)",
    color: "#2E8B3D",
    cursor: "pointer",
  },
  mobileBrand: { display: "inline-flex", color: "#2E8B3D", fontWeight: 800, fontSize: 19 },
  backdrop: {
    position: "fixed",
    inset: 0,
    background: "rgba(8, 16, 10, 0.45)",
    zIndex: 40,
    transition: "opacity 0.2s ease",
  },
  menuDrawer: {
    position: "fixed",
    top: 0,
    bottom: 0,
    left: 0,
    width: "min(280px, 82vw)",
    zIndex: 50,
    background: "linear-gradient(180deg, #0f3d24 0%, #0b2e1b 100%)",
    boxShadow: "4px 0 24px rgba(0,0,0,0.35)",
    transition: "transform 0.24s ease",
  },
  drawerClose: {
    position: "absolute",
    top: 14,
    right: 12,
    zIndex: 2,
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    width: 36,
    height: 36,
    border: "none",
    borderRadius: 9,
    background: "rgba(255,255,255,0.12)",
    color: "#e5efe9",
    cursor: "pointer",
  },
};
