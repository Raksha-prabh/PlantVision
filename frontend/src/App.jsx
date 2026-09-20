import { BrowserRouter, Routes, Route, NavLink } from "react-router-dom";
import DiseaseDetection from "./DiseaseDetection";
import WeatherSoilAdvisory from "./WeatherSoilAdvisory";
import YieldPrediction from "./YieldPrediction";

function NavBar() {
  const linkStyle = ({ isActive }) => ({
    padding: "10px 16px",
    textDecoration: "none",
    color: isActive ? "#2E8B3D" : "#444",
    fontWeight: isActive ? 700 : 500,
    borderBottom: isActive ? "3px solid #2E8B3D" : "3px solid transparent",
  });

  return (
    <nav
      style={{
        display: "flex",
        gap: 8,
        borderBottom: "1px solid #ddd",
        padding: "0 20px",
        fontFamily: "system-ui, -apple-system, sans-serif",
        background: "#fff",
      }}
    >
      <NavLink to="/" end style={linkStyle}>
        Disease Detection
      </NavLink>
      <NavLink to="/weather-soil" style={linkStyle}>
        Weather & Soil Advisory
      </NavLink>
      <NavLink to="/yield" style={linkStyle}>
        Yield Prediction
      </NavLink>
    </nav>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <NavBar />
      <Routes>
        <Route path="/" element={<DiseaseDetection />} />
        <Route path="/weather-soil" element={<WeatherSoilAdvisory />} />
        <Route path="/yield" element={<YieldPrediction />} />
      </Routes>
    </BrowserRouter>
  );
}
