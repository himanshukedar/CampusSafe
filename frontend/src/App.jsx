
import { BrowserRouter, Routes, Route } from "react-router-dom";

import AppLayout from "./components/layout/AppLayout";

import Dashboard from "./pages/Dashboard";
import CampusMapPage from "./pages/CampusMapPage";
import RoutePlanner from "./pages/RoutePlanner";
import HazardReports from "./pages/HazardReports";
import RiskAnalytics from "./pages/RiskAnalytics";
import AdminDashboard from "./pages/AdminDashboard";


function PlaceholderPage({ title }) {
  return (
    <div className="card" style={{ padding: "28px" }}>
      <h2>{title}</h2>
      <p style={{ color: "var(--text-secondary)", marginTop: "8px" }}>
        This section is under development.
      </p>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<Dashboard />} />

          <Route path="/map" element={<CampusMapPage />} />

          <Route path="/routes" element={<RoutePlanner />} />

          <Route path="/hazards" element={<HazardReports />} />

          <Route path="/analytics" element={<RiskAnalytics />} />

          <Route path="/admin" element={<AdminDashboard />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
