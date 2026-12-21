
import { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  Search,
  Plus,
  MapPin,
  Clock,
  ShieldCheck,
  X,
} from "lucide-react";

const API_BASE = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

const emptyForm = {
  title: "",
  location: "",
  category: "Infrastructure",
  severity: "Medium",
  description: "",
};

export default function HazardReports() {
  const [reports, setReports] = useState([]);
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("All");
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState(emptyForm);

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Fetch reports from backend
  const fetchReports = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await fetch(`${API_BASE}/api/hazards`);

      if (!response.ok) {
        throw new Error("Unable to fetch hazard reports.");
      }

      const data = await response.json();
      setReports(data.reports || []);
    } catch (err) {
      setError(err.message || "Backend connection failed.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReports();
  }, []);

  // Search and severity filter
  const filteredReports = useMemo(() => {
    return reports.filter((report) => {
      const matchesSearch =
        `${report.title} ${report.location} ${report.id}`
          .toLowerCase()
          .includes(search.toLowerCase());

      const matchesFilter =
        filter === "All" || report.severity === filter;

      return matchesSearch && matchesFilter;
    });
  }, [reports, search, filter]);

  // Submit new report
  const handleSubmit = async (event) => {
    event.preventDefault();

    try {
      setSubmitting(true);
      setError("");
      setSuccess("");

      const response = await fetch(`${API_BASE}/api/hazards`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(form),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to submit hazard report."
        );
      }

      setForm(emptyForm);
      setShowForm(false);
      setSuccess("Hazard report submitted successfully!");

      await fetchReports();
    } catch (err) {
      setError(err.message || "Unable to submit report.");
    } finally {
      setSubmitting(false);
    }
  };

  const getSeverityClass = (severity) =>
    (severity || "low").toLowerCase();

  const getStatusClass = (status) =>
    (status || "pending").toLowerCase().replace(" ", "-");

  const highCount = reports.filter(
    (r) => r.severity === "High"
  ).length;

  const pendingCount = reports.filter(
    (r) => r.status === "Pending"
  ).length;

  const resolvedCount = reports.filter(
    (r) => r.status === "Resolved"
  ).length;

  return (
    <div className="hazard-page">
      <div className="hazard-header">
        <div>
          <h2>Hazard Reports</h2>
          <p>Track and manage campus safety concerns.</p>
        </div>

        <button
          className="btn hazard-add-btn"
          onClick={() => {
            setError("");
            setSuccess("");
            setShowForm(true);
          }}
        >
          <Plus size={17} />
          Report Hazard
        </button>
      </div>

      {error && (
        <div className="hazard-alert error">
          <AlertTriangle size={17} />
          {error}
        </div>
      )}

      {success && (
        <div className="hazard-alert success">
          <ShieldCheck size={17} />
          {success}
        </div>
      )}

      <div className="hazard-stats">
        <div className="card hazard-stat">
          <AlertTriangle />
          <div>
            <span>Total Reports</span>
            <h3>{reports.length}</h3>
          </div>
        </div>

        <div className="card hazard-stat">
          <AlertTriangle className="high-icon" />
          <div>
            <span>High Severity</span>
            <h3>{highCount}</h3>
          </div>
        </div>

        <div className="card hazard-stat">
          <Clock />
          <div>
            <span>Pending Reports</span>
            <h3>{pendingCount}</h3>
          </div>
        </div>

        <div className="card hazard-stat">
          <ShieldCheck />
          <div>
            <span>Resolved Reports</span>
            <h3>{resolvedCount}</h3>
          </div>
        </div>
      </div>

      <div className="card hazard-list-card">
        <div className="hazard-toolbar">
          <div className="hazard-search">
            <Search size={17} />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search reports..."
            />
          </div>

          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="All">All Severities</option>
            <option value="High">High</option>
            <option value="Medium">Medium</option>
            <option value="Low">Low</option>
          </select>
        </div>

        <div className="hazard-table-wrap">
          <table className="hazard-table">
            <thead>
              <tr>
                <th>Report</th>
                <th>Location</th>
                <th>Category</th>
                <th>Severity</th>
                <th>Status</th>
                <th>Reported On</th>
              </tr>
            </thead>

            <tbody>
              {!loading &&
                filteredReports.map((report) => (
                  <tr key={report.id}>
                    <td>
                      <strong>{report.title}</strong>
                      <small>{report.id}</small>
                    </td>

                    <td>
                      <span className="hazard-location">
                        <MapPin size={14} />
                        {report.location}
                      </span>
                    </td>

                    <td>{report.category}</td>

                    <td>
                      <span
                        className={`hazard-badge ${getSeverityClass(
                          report.severity
                        )}`}
                      >
                        {report.severity}
                      </span>
                    </td>

                    <td>
                      <span
                        className={`status-badge ${getStatusClass(
                          report.status
                        )}`}
                      >
                        {report.status}
                      </span>
                    </td>

                    <td>{report.date}</td>
                  </tr>
                ))}
            </tbody>
          </table>

          {loading && (
            <div className="hazard-empty">
              Loading hazard reports...
            </div>
          )}

          {!loading && filteredReports.length === 0 && (
            <div className="hazard-empty">
              No matching hazard reports found.
            </div>
          )}
        </div>
      </div>

      {showForm && (
        <div className="hazard-modal-overlay">
          <div className="card hazard-modal">
            <div className="hazard-modal-header">
              <div>
                <h3>Report a Hazard</h3>
                <p>Add a new campus safety concern.</p>
              </div>

              <button
                className="hazard-close-btn"
                onClick={() => setShowForm(false)}
                type="button"
              >
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleSubmit}>
              <label>Hazard Title</label>
              <input
                required
                minLength={3}
                maxLength={150}
                value={form.title}
                onChange={(e) =>
                  setForm({ ...form, title: e.target.value })
                }
                placeholder="e.g. Broken streetlight"
              />

              <label>Location</label>
              <input
                required
                minLength={2}
                maxLength={200}
                value={form.location}
                onChange={(e) =>
                  setForm({ ...form, location: e.target.value })
                }
                placeholder="Enter campus location"
              />

              <div className="hazard-form-row">
                <div>
                  <label>Category</label>
                  <select
                    value={form.category}
                    onChange={(e) =>
                      setForm({ ...form, category: e.target.value })
                    }
                  >
                    <option>Infrastructure</option>
                    <option>Lighting</option>
                    <option>Environmental</option>
                    <option>Traffic</option>
                    <option>Other</option>
                  </select>
                </div>

                <div>
                  <label>Severity</label>
                  <select
                    value={form.severity}
                    onChange={(e) =>
                      setForm({ ...form, severity: e.target.value })
                    }
                  >
                    <option>Low</option>
                    <option>Medium</option>
                    <option>High</option>
                  </select>
                </div>
              </div>

              <label>Description</label>
              <textarea
                rows="3"
                value={form.description}
                onChange={(e) =>
                  setForm({
                    ...form,
                    description: e.target.value,
                  })
                }
                placeholder="Describe the safety concern..."
              />

              <div className="hazard-form-actions">
                <button
                  type="button"
                  className="btn hazard-cancel-btn"
                  onClick={() => setShowForm(false)}
                  disabled={submitting}
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  className="btn hazard-add-btn"
                  disabled={submitting}
                >
                  {submitting ? "Submitting..." : "Submit Report"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      <p className="hazard-disclaimer">
        Reports are fetched from the Campus Safety Intelligence backend.
      </p>
    </div>
  );
}
