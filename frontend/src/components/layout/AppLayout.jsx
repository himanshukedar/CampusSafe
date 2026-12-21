
import { useState } from "react";
import { Outlet, useLocation, useNavigate } from "react-router-dom";

import Sidebar from "./Sidebar";
import Topbar from "./Topbar";

const pageDetails = {
  "/": {
    title: "Overview",
    subtitle: "Campus road safety intelligence",
  },
  "/map": {
    title: "Campus Map",
    subtitle: "Explore campus roads and safety zones",
  },
  "/routes": {
    title: "Route Planner",
    subtitle: "Find safer routes across campus",
  },
  "/hazards": {
    title: "Hazard Reports",
    subtitle: "Monitor reported safety concerns",
  },
  "/analytics": {
    title: "Risk Analytics",
    subtitle: "Analyze campus road risk patterns",
  },
  "/admin": {
    title: "Admin Dashboard",
    subtitle: "Manage campus safety intelligence",
  },
};

export default function AppLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const location = useLocation();
  const navigate = useNavigate();

  const currentPage =
    pageDetails[location.pathname] || pageDetails["/"];

  const handleNavigate = (path) => {
    navigate(path);
    setMobileOpen(false);
  };

  return (
    <div
      className={`app-layout ${
        collapsed ? "layout-collapsed" : ""
      } ${mobileOpen ? "mobile-sidebar-open" : ""}`}
    >
      <Sidebar
        activePath={location.pathname}
        collapsed={collapsed}
        onToggle={() => setCollapsed((prev) => !prev)}
        onNavigate={handleNavigate}
      />

      {mobileOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <div className="main-shell">
        <Topbar
          title={currentPage.title}
          subtitle={currentPage.subtitle}
          onMenuClick={() => setMobileOpen((prev) => !prev)}
        />

        <main className="page-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
