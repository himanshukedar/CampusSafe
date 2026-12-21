
import { useCallback, useEffect, useState } from "react";
import {
  Database,
  Server,
  Map,
  Activity,
  RefreshCw,
  ShieldCheck,
  FileText,
  Settings,
  CheckCircle2,
  AlertCircle,
  Clock,
  AlertTriangle,
} from "lucide-react";

const API_BASE = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export default function AdminDashboard() {
  const [health, setHealth] = useState(null);
  const [hazards, setHazards] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");
  const [updatingId, setUpdatingId] = useState(null);

  const fetchAdminData = useCallback(async () => {
    try {
      setError("");

      const [healthResponse, hazardResponse] = await Promise.all([
        fetch(`${API_BASE}/api/health`),
        fetch(`${API_BASE}/api/hazards`),
      ]);

      if (!healthResponse.ok || !hazardResponse.ok) {
        throw new Error("Unable to load admin data from backend.");
      }

      const healthData = await healthResponse.json();
      const hazardData = await hazardResponse.json();

      setHealth(healthData);
      setHazards(hazardData.reports || []);
    } catch (err) {
      setError(err.message || "Backend connection failed.");
      setHealth(null);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    fetchAdminData();
  }, [fetchAdminData]);

  const handleRefresh = () => {
    setRefreshing(true);
    fetchAdminData();
  };

  const handleStatusChange = async (reportId, newStatus) => {
    try {
      setUpdatingId(reportId);
      setError("");

      const response = await fetch(
        `${API_BASE}/api/hazards/${reportId}/status`,
        {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ status: newStatus }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to update status.");
      }

      setHazards((previous) =>
        previous.map((report) =>
          report.id === reportId ? data.report : report
        )
      );
    } catch (err) {
      setError(err.message || "Status update failed.");
    } finally {
      setUpdatingId(null);
    }
  };

  const pendingCount = hazards.filter(
    (report) => report.status === "Pending"
  ).length;

  const progressCount = hazards.filter(
    (report) => report.status === "In Progress"
  ).length;

  const resolvedCount = hazards.filter(
    (report) => report.status === "Resolved"
  ).length;

  const highCount = hazards.filter(
    (report) => report.severity === "High"
  ).length;

  // Actual backend data source status
  const sources = [
    {
      name: "Campus GeoJSON",
      detail: "Campus boundary and mapped features",
      file: "campus.geojson",
      available: health?.campus_geojson_available === true,
      icon: Map,
    },
    {
      name: "Walking Network Graph",
      detail: "VNIT pedestrian road network",
      file: "risk_enriched_walk_graph.graphml",
      available: health?.graph_available === true,
      icon: Activity,
    },
    {
      name: "Road Risk Dataset",
      detail: "Segment-level risk scores",
      file: "road_risk_scores.csv",
      available: health?.dataset_loaded === true,
      icon: Database,
    },
  ];

  const sourceCount = sources.filter(
    (source) => source.available
  ).length;

  return (
    <div className="admin-page">
      <div className="admin-heading">
        <div>
          <h2>System Administration</h2>
          <p>Monitor and manage the campus safety intelligence platform.</p>
        </div>

        <div className="admin-mode">
          <span />
          Development Mode
        </div>
      </div>

      {error && (
        <div className="admin-alert error">
          <AlertCircle size={17} />
          {error}
        </div>
      )}

      <div className="admin-overview">
        <div className="card admin-overview-card">
          <div className="admin-icon">
            <Server />
          </div>
          <div>
            <span>Application Status</span>
            <h3>{health ? "Backend Active" : "Unavailable"}</h3>
            <small>
              {health ? (
                <><CheckCircle2 size={13} /> API responding</>
              ) : (
                <><AlertCircle size={13} /> Connection unavailable</>
              )}
            </small>
          </div>
        </div>

        <div className="card admin-overview-card">
          <div className="admin-icon">
            <Database />
          </div>
          <div>
            <span>Road Segments</span>
            <h3>{health?.total_segments ?? "—"}</h3>
            <small>Backend risk dataset</small>
          </div>
        </div>

        <div className="card admin-overview-card">
          <div className="admin-icon">
            <ShieldCheck />
          </div>
          <div>
            <span>High Severity Hazards</span>
            <h3>{highCount}</h3>
            <small>Submitted reports</small>
          </div>
        </div>

        <div className="card admin-overview-card">
          <div className="admin-icon">
            <Activity />
          </div>
          <div>
            <span>Total Hazard Reports</span>
            <h3>{hazards.length}</h3>
            <small>Stored in backend</small>
          </div>
        </div>
      </div>

      <div className="admin-content-grid">
        <div className="card admin-sources-card">
          <div className="admin-section-heading">
            <div>
              <h3>Data Source Management</h3>
              <p>
                {loading
                  ? "Checking backend data sources..."
                  : `${sourceCount} of ${sources.length} data sources available`}
              </p>
            </div>
            <Database size={19} />
          </div>

          <div className="admin-source-list">
            {sources.map((source) => {
              const Icon = source.icon;

              return (
                <div className="admin-source-item" key={source.name}>
                  <div className="admin-source-icon">
                    <Icon size={19} />
                  </div>

                  <div className="admin-source-info">
                    <strong>{source.name}</strong>
                    <p>{source.detail}</p>
                    <code>{source.file}</code>
                  </div>

                  <span
                    className={`admin-source-status ${
                      source.available ? "available" : "unavailable"
                    }`}
                  >
                    {loading ? (
                      <><Clock size={13} /> Checking</>
                    ) : source.available ? (
                      <><CheckCircle2 size={13} /> Available</>
                    ) : (
                      <><AlertCircle size={13} /> Unavailable</>
                    )}
                  </span>
                </div>
              );
            })}
          </div>
        </div>

        <div className="card admin-system-card">
          <div className="admin-section-heading">
            <div>
              <h3>System Configuration</h3>
              <p>Platform integration status.</p>
            </div>
            <Settings size={19} />
          </div>

          <div className="admin-check-list">
            <div>
              <CheckCircle2 />
              <span>React frontend setup</span>
              <strong>Done</strong>
            </div>

            <div>
              {health?.campus_geojson_available ? <CheckCircle2 /> : <AlertCircle />}
              <span>Campus GeoJSON integration</span>
              <strong>
                {health?.campus_geojson_available ? "Connected" : "Unavailable"}
              </strong>
            </div>

            <div>
              {health ? <CheckCircle2 /> : <AlertCircle />}
              <span>FastAPI connection</span>
              <strong>{health ? "Connected" : "Offline"}</strong>
            </div>

            <div>
              {health?.dataset_loaded ? <CheckCircle2 /> : <Clock />}
              <span>Live risk data integration</span>
              <strong>
                {health?.dataset_loaded ? "Connected" : "Pending"}
              </strong>
            </div>

            <div>
              {health?.routing_available ? <CheckCircle2 /> : <AlertCircle />}
              <span>Route calculation engine</span>
              <strong>
                {health?.routing_available ? "Available" : "Unavailable"}
              </strong>
            </div>

            <div>
              <Clock />
              <span>User authentication</span>
              <strong>Pending</strong>
            </div>
          </div>
        </div>
      </div>

      <div className="card admin-activity-card">
        <div className="admin-section-heading">
          <div>
            <h3>Hazard Report Management</h3>
            <p>Review submitted campus safety reports and update their status.</p>
          </div>

          <div style={{ display: "flex", gap: "12px", alignItems: "center" }}>
            <button
              className="btn"
              onClick={handleRefresh}
              disabled={refreshing}
              type="button"
            >
              <RefreshCw size={15} />
              {refreshing ? "Refreshing..." : "Refresh"}
            </button>
            <AlertTriangle size={19} />
          </div>
        </div>

        <div className="admin-hazard-summary">
          <div>
            <span>Pending</span>
            <strong>{pendingCount}</strong>
          </div>
          <div>
            <span>In Progress</span>
            <strong>{progressCount}</strong>
          </div>
          <div>
            <span>Resolved</span>
            <strong>{resolvedCount}</strong>
          </div>
        </div>

        {loading ? (
          <p className="admin-empty">Loading hazard reports...</p>
        ) : hazards.length === 0 ? (
          <p className="admin-empty">No hazard reports submitted yet.</p>
        ) : (
          <div className="admin-hazard-list">
            {hazards.map((report) => (
              <div className="admin-hazard-item" key={report.id}>
                <div className="admin-hazard-details">
                  <strong>{report.title}</strong>
                  <p>
                    {report.id} · {report.location}
                  </p>
                  <small>
                    {report.category} · {report.severity} · {report.date}
                  </small>
                  {report.description && (
                    <p>{report.description}</p>
                  )}
                </div>

                <div className="admin-hazard-action">
                  <label htmlFor={`status-${report.id}`}>
                    Report Status
                  </label>
                  <select
                    id={`status-${report.id}`}
                    value={report.status}
                    disabled={updatingId === report.id}
                    onChange={(event) =>
                      handleStatusChange(report.id, event.target.value)
                    }
                  >
                    <option value="Pending">Pending</option>
                    <option value="In Progress">In Progress</option>
                    <option value="Resolved">Resolved</option>
                  </select>

                  {updatingId === report.id && (
                    <small>Updating...</small>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card admin-activity-card">
        <div className="admin-section-heading">
          <div>
            <h3>Platform Information</h3>
            <p>Current development environment.</p>
          </div>
          <FileText size={19} />
        </div>

        <div className="admin-info-grid">
          <div>
            <span>Project</span>
            <strong>Campus Safety Intelligence</strong>
          </div>
          <div>
            <span>Study Area</span>
            <strong>VNIT Nagpur</strong>
          </div>
          <div>
            <span>Frontend</span>
            <strong>React + Vite</strong>
          </div>
          <div>
            <span>Mapping</span>
            <strong>Leaflet + OpenStreetMap</strong>
          </div>
          <div>
            <span>Backend</span>
            <strong>FastAPI · Connected</strong>
          </div>
          <div>
            <span>Environment</span>
            <strong>Local Development</strong>
          </div>
        </div>
      </div>

      <p className="admin-disclaimer">
        Live data source statuses and hazard reports are retrieved from
        the FastAPI backend. Authentication and role-based access control
        are not yet configured.
      </p>
    </div>
  );
}
