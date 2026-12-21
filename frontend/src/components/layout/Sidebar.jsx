
import {
  LayoutDashboard,
  Map,
  Route,
  AlertTriangle,
  ChartNoAxesCombined,
  ShieldCheck,
  ChevronLeft,
  ChevronRight,
  Shield,
} from "lucide-react";

const navigation = [
  {
    title: "MAIN MENU",
    items: [
      { label: "Overview", icon: LayoutDashboard, path: "/" },
      { label: "Campus Map", icon: Map, path: "/map" },
      { label: "Route Planner", icon: Route, path: "/routes" },
    ],
  },
  {
    title: "INTELLIGENCE",
    items: [
      { label: "Hazard Reports", icon: AlertTriangle, path: "/hazards" },
      { label: "Risk Analytics", icon: ChartNoAxesCombined, path: "/analytics" },
    ],
  },
  {
    title: "MANAGEMENT",
    items: [
      { label: "Admin Dashboard", icon: ShieldCheck, path: "/admin" },
    ],
  },
];

export default function Sidebar({
  activePath = "/",
  collapsed = false,
  onToggle,
  onNavigate,
}) {
  return (
    <aside className={`sidebar ${collapsed ? "sidebar-collapsed" : ""}`}>
      <div className="sidebar-brand">
        <div className="brand-icon">
          <Shield size={22} />
        </div>

        {!collapsed && (
          <div className="brand-text">
            <h3>Campus<span>Safe</span></h3>
            <p>INTELLIGENCE SYSTEM</p>
          </div>
        )}
      </div>

      <div className="sidebar-content">
        {navigation.map((group) => (
          <div className="nav-group" key={group.title}>
            {!collapsed && (
              <p className="nav-group-title">{group.title}</p>
            )}

            {group.items.map((item) => {
              const Icon = item.icon;
              const active = activePath === item.path;

              return (
                <button
                  key={item.path}
                  className={`nav-item ${active ? "active" : ""}`}
                  onClick={() => onNavigate(item.path)}
                  title={collapsed ? item.label : ""}
                >
                  <Icon size={19} strokeWidth={1.8} />

                  {!collapsed && <span>{item.label}</span>}

                  {active && <div className="nav-active-indicator" />}
                </button>
              );
            })}
          </div>
        ))}
      </div>

      <div className="sidebar-bottom">
        {!collapsed && (
          <div className="sidebar-status">
            <div className="status-dot" />
            <div>
              <p>System Status</p>
              <span>Operational</span>
            </div>
          </div>
        )}

        <button
          className="sidebar-toggle"
          onClick={onToggle}
          title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {collapsed ? (
            <ChevronRight size={18} />
          ) : (
            <ChevronLeft size={18} />
          )}
          {!collapsed && <span>Collapse sidebar</span>}
        </button>
      </div>
    </aside>
  );
}
