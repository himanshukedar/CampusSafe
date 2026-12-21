
import { useEffect, useState } from "react";

import {
  Activity,
  AlertTriangle,
  ShieldCheck,
  MapPin,
  Clock,
  Navigation,
  TrendingUp,
} from "lucide-react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const API_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

// --------------------------------------------------
// HELPERS
// --------------------------------------------------

function formatNumber(value) {
  return Number(value || 0).toLocaleString("en-IN");
}

function getRiskColor(category) {
  const value = String(category || "").toLowerCase();

  if (value === "high") return "red";
  if (value === "medium") return "yellow";
  if (value === "low") return "green";

  return "gray";
}

// --------------------------------------------------
// STAT CARD
// --------------------------------------------------

function StatCard({
  title,
  value,
  description,
  icon: Icon,
  color,
}) {
  return (
    <div className="card stat-card">
      <div className="stat-card-top">
        <div className={`stat-icon ${color}`}>
          <Icon size={21} />
        </div>

        <span className="stat-trend">
          LIVE
        </span>
      </div>

      <div className="stat-card-value">
        {value}
      </div>

      <div className="stat-card-title">
        {title}
      </div>

      <div className="stat-card-description">
        {description}
      </div>
    </div>
  );
}

// --------------------------------------------------
// SECTION HEADER
// --------------------------------------------------

function SectionHeader({ title, subtitle }) {
  return (
    <div className="section-header">
      <div>
        <h3>{title}</h3>
        <p>{subtitle}</p>
      </div>
    </div>
  );
}

// --------------------------------------------------
// CHART TOOLTIP
// --------------------------------------------------

function DataTooltip({ active, payload, label }) {
  if (active && payload && payload.length) {
    return (
      <div className="chart-tooltip">
        <p>{label}</p>
        <strong>
          {formatNumber(payload[0].value)}
        </strong>
        <span>Segments</span>
      </div>
    );
  }

  return null;
}

// --------------------------------------------------
// DASHBOARD
// --------------------------------------------------

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [highRiskSegments, setHighRiskSegments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // ----------------------------------------------
  // FETCH REAL BACKEND DATA
  // ----------------------------------------------

  useEffect(() => {
    const controller = new AbortController();

    async function loadDashboard() {
      try {
        setLoading(true);
        setError("");

        const [summaryResponse, riskResponse] =
          await Promise.all([
            fetch(
              `${API_URL}/api/dashboard/summary`,
              { signal: controller.signal }
            ),

            fetch(
              `${API_URL}/api/risks/segments?category=High&limit=100`,
              { signal: controller.signal }
            ),
          ]);

        if (!summaryResponse.ok) {
          throw new Error("Dashboard summary API failed");
        }

        if (!riskResponse.ok) {
          throw new Error("High risk segments API failed");
        }

        const summaryData = await summaryResponse.json();
        const riskData = await riskResponse.json();

        setSummary(summaryData);
        setHighRiskSegments(riskData.segments || []);
      } catch (err) {
        if (err.name !== "AbortError") {
          setError(err.message);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadDashboard();

    return () => controller.abort();
  }, []);

  // ----------------------------------------------
  // LOADING STATE
  // ----------------------------------------------

  if (loading) {
    return (
      <div className="dashboard-page">
        <div className="map-loading">
          Loading live campus intelligence...
        </div>
      </div>
    );
  }

  // ----------------------------------------------
  // ERROR STATE
  // ----------------------------------------------

  if (error) {
    return (
      <div className="dashboard-page">
        <div className="map-error">
          <h3>Unable to load dashboard</h3>
          <p>{error}</p>
          <small>
            Check whether the FastAPI backend is running.
          </small>
        </div>
      </div>
    );
  }

  if (!summary) return null;

  // ----------------------------------------------
  // REAL API DATA
  // ----------------------------------------------

  const categories = summary.risk_categories || {};
  const accessStatuses = summary.access_status || {};

  const totalSegments = summary.total_segments || 0;
  const averageRisk = summary.average_risk_score ?? 0;
  const verificationRequired =
    summary.field_verification_required || 0;

  const highRisk = categories["High"] || 0;
  const mediumRisk = categories["Medium"] || 0;
  const lowRisk = categories["Low"] || 0;
  const insufficientData =
    categories["Insufficient Data"] || 0;

  // ----------------------------------------------
  // CHART DATA
  // ----------------------------------------------

    const riskCategoryData = [
        {
        category: "High",
        count: highRisk,
        },
        {
        category: "Medium",
        count: mediumRisk,
        },
        {
        category: "Low",
        count: lowRisk,
        },
        {
        category: "Insufficient",
        count: insufficientData,
        },
    ];

    const accessData = Object.entries(accessStatuses).map(
        ([status, count]) => ({
        status:
            status.length > 19
            ? status.slice(0, 17) + "..."
            : status,
        count,
        })
    );

    // ----------------------------------------------
    // PAGE
    // ----------------------------------------------

    return (
        <div className="dashboard-page">

        {/* PAGE INTRO */}

        <div className="dashboard-welcome">
            <div>
            <div className="welcome-label">
                <Activity size={15} />
                CAMPUS INTELLIGENCE
            </div>

            <h1>Campus Safety Overview</h1>

            <p>
                Monitor actual road conditions, identify
                potential hazards and understand campus
                risk patterns.
            </p>
            </div>

            <div className="dashboard-date">
            <Clock size={15} />
            <span>Live Dataset Overview</span>
            </div>
        </div>

        {/* STATISTICS */}

        <div className="stats-grid">

            <StatCard
            title="Total Road Segments"
            value={formatNumber(totalSegments)}
            description="Actual mapped road segments"
            icon={Navigation}
            color="blue"
            />

            <StatCard
            title="High Risk Segments"
            value={formatNumber(highRisk)}
            description="Classified as high risk"
            icon={AlertTriangle}
            color="red"
            />

            <StatCard
            title="Average Risk Score"
            value={Number(averageRisk).toFixed(2)}
            description="Out of 100 risk points"
            icon={Activity}
            color="yellow"
            />

            <StatCard
            title="Verification Required"
            value={formatNumber(verificationRequired)}
            description="Require field verification"
            icon={ShieldCheck}
            color="green"
            />

        </div>

        {/* CHARTS */}

        <div className="dashboard-charts-grid">

            {/* RISK CATEGORY */}

            <div className="card dashboard-chart-card">

            <SectionHeader
                title="Risk Category Distribution"
                subtitle="Actual classification of road segments"
            />

            <div className="chart-container">

                <ResponsiveContainer width="100%" height="100%">

                <BarChart
                    data={riskCategoryData}
                    margin={{
                    top: 10,
                    right: 15,
                    left: 0,
                    bottom: 5,
                    }}
                >

                    <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#253342"
                    vertical={false}
                    />

                    <XAxis
                    dataKey="category"
                    stroke="#718196"
                    tickLine={false}
                    axisLine={false}
                    fontSize={10}
                    />

                    <YAxis
                    stroke="#718196"
                    tickLine={false}
                    axisLine={false}
                    fontSize={10}
                    />

                    <Tooltip
                    content={<DataTooltip />}
                    cursor={{
                        fill: "rgba(255,255,255,0.03)",
                    }}
                    />

                    <Bar
                    dataKey="count"
                    fill="#35d6c0"
                    radius={[5, 5, 0, 0]}
                    barSize={35}
                    />

                </BarChart>

                </ResponsiveContainer>

            </div>
            </div>

            {/* ACCESS STATUS */}

            <div className="card dashboard-chart-card">

            <SectionHeader
                title="Road Access Status"
                subtitle="Actual access classification from dataset"
            />

            <div className="chart-container">

                <ResponsiveContainer width="100%" height="100%">

                <BarChart
                    data={accessData}
                    layout="vertical"
                    margin={{
                    top: 5,
                    right: 15,
                    left: 5,
                    bottom: 5,
                    }}
                >

                    <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#253342"
                    horizontal={false}
                    />

                    <XAxis
                    type="number"
                    stroke="#718196"
                    tickLine={false}
                    axisLine={false}
                    fontSize={10}
                    />

                    <YAxis
                    type="category"
                    dataKey="status"
                    stroke="#91a0b2"
                    tickLine={false}
                    axisLine={false}
                    fontSize={9}
                    width={105}
                    />

                    <Tooltip
                    content={<DataTooltip />}
                    cursor={{
                        fill: "rgba(255,255,255,0.03)",
                    }}
                    />

                    <Bar
                    dataKey="count"
                    fill="#55a7ff"
                    radius={[0, 5, 5, 0]}
                    barSize={15}
                    />

                </BarChart>

                </ResponsiveContainer>

            </div>
            </div>

      </div>

      {/* LOWER SECTION */}

      <div className="dashboard-bottom-grid">

        {/* HIGH RISK SEGMENTS */}

        <div className="card recent-risk-card">

          <SectionHeader
            title="High Risk Road Segments"
            subtitle="Actual high-risk records from backend"
          />

          <div className="risk-zone-list">

            {highRiskSegments.length > 0 ? (

              highRiskSegments.slice(0, 5).map(
                (segment, index) => {

                  const category =
                    segment.risk_category || "Unknown";

                  return (
                    <div
                      className="risk-zone-item"
                      key={segment.segment_id || index}
                    >

                      <div className="risk-zone-icon">
                        <MapPin size={18} />
                      </div>

                      <div className="risk-zone-info">

                        <h4>
                          {segment.road_name ||
                            segment.segment_id}
                        </h4>

                        <p>
                          {segment.risk_reasons ||
                            "No additional risk information"}
                        </p>

                      </div>

                      <div className="risk-zone-score">

                        <strong>
                          {segment.risk_score ?? "N/A"}
                        </strong>

                        <span
                          className={`risk-badge ${getRiskColor(category)}`}
                        >
                          {category}
                        </span>

                      </div>

                    </div>
                  );
                }
              )

            ) : (

              <p style={{ color: "var(--text-secondary)" }}>
                No high-risk segments found in the dataset.
              </p>

            )}

          </div>
        </div>

        {/* SAFETY SUMMARY */}

        <div className="card safety-summary-card">

          <SectionHeader
            title="Safety Summary"
            subtitle="Actual risk classification"
          />

          <div className="safety-summary-content">

            <div className="summary-item">
              <span className="summary-dot red-dot" />
              <span>High Risk</span>
              <strong>{formatNumber(highRisk)}</strong>
            </div>

            <div className="summary-item">
              <span className="summary-dot yellow-dot" />
              <span>Medium Risk</span>
              <strong>{formatNumber(mediumRisk)}</strong>
            </div>

            <div className="summary-item">
              <span className="summary-dot green-dot" />
              <span>Low Risk</span>
              <strong>{formatNumber(lowRisk)}</strong>
            </div>

            <div className="summary-item">
              <span className="summary-dot" />
              <span>Insufficient Data</span>
              <strong>{formatNumber(insufficientData)}</strong>
            </div>

            <div className="summary-total">

              <div>
                <span>Total Segments</span>
                <h2>{formatNumber(totalSegments)}</h2>
              </div>

              <div className="summary-total-icon">
                <TrendingUp size={24} />
              </div>

            </div>

          </div>
        </div>

      </div>

      {/* FOOTER */}

      <div className="dashboard-footer-note">
        <Activity size={14} />

        <span>
          Live data retrieved from the VNIT road-risk
          dataset through the FastAPI backend.
          Risk classifications reflect available data;
          insufficient data does not mean a road is safe.
        </span>
      </div>

    </div>
  );
}
