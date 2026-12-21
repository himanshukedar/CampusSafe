
import { useEffect, useState } from "react";

import {
  Activity,
  AlertTriangle,
  TrendingUp,
  MapPinned,
} from "lucide-react";

import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  CartesianGrid,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";

const API_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

const COLORS = {
  Low: "#39cf91",
  Medium: "#f5bd55",
  High: "#f16f76",
  "Insufficient Data": "#35d6c0",
};

const tooltipStyle = {
  background: "#141e29",
  border: "1px solid #253342",
  borderRadius: "8px",
  color: "#e8edf5",
};

function formatNumber(value) {
  return Number(value || 0).toLocaleString("en-IN");
}

export default function RiskAnalytics() {
  const [summary, setSummary] = useState(null);
  const [highRiskSegments, setHighRiskSegments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // ---------------------------------------------
  // FETCH BACKEND DATA
  // ---------------------------------------------

  useEffect(() => {
    const controller = new AbortController();

    async function loadAnalytics() {
      try {
        setLoading(true);
        setError("");

        const [summaryResponse, riskResponse] =
          await Promise.all([
            fetch(`${API_URL}/api/dashboard/summary`, {
              signal: controller.signal,
            }),

            fetch(
              `${API_URL}/api/risks/segments?category=High&limit=100`,
              {
                signal: controller.signal,
              }
            ),
          ]);

        if (!summaryResponse.ok || !riskResponse.ok) {
          throw new Error("Unable to fetch analytics data");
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

    loadAnalytics();

    return () => controller.abort();
  }, []);

  // ---------------------------------------------
  // LOADING / ERROR
  // ---------------------------------------------

  if (loading) {
    return (
      <div className="analytics-page">
        <div className="map-loading">
          Loading real campus risk analytics...
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="analytics-page">
        <div className="map-error">
          <h3>Unable to load analytics</h3>
          <p>{error}</p>
          <small>
            Check whether the FastAPI backend is running.
          </small>
        </div>
      </div>
    );
  }

  if (!summary) return null;

  // ---------------------------------------------
  // PROCESS REAL DATA
  // ---------------------------------------------

  const categories = summary.risk_categories || {};
  const accessStatuses = summary.access_status || {};

  const totalSegments = summary.total_segments || 0;
  const averageRisk = summary.average_risk_score ?? 0;

  const highRisk = categories.High || 0;
  const mediumRisk = categories.Medium || 0;
  const lowRisk = categories.Low || 0;

  const insufficientData =
    categories["Insufficient Data"] || 0;

  const verificationRequired =
    summary.field_verification_required || 0;

  const highRiskPercentage =
    totalSegments > 0
      ? ((highRisk / totalSegments) * 100).toFixed(2)
      : "0.00";

  // ---------------------------------------------
  // RISK DISTRIBUTION
  // ---------------------------------------------

  const distributionData = [
    {
      name: "Low",
      value: lowRisk,
      color: COLORS.Low,
    },
    {
      name: "Medium",
      value: mediumRisk,
      color: COLORS.Medium,
    },
    {
      name: "High",
      value: highRisk,
      color: COLORS.High,
    },
    {
      name: "Insufficient Data",
      value: insufficientData,
      color: COLORS["Insufficient Data"],
    },
  ];

  // ---------------------------------------------
  // ACCESS DISTRIBUTION
  // ---------------------------------------------

  const accessData = Object.entries(accessStatuses).map(
    ([status, count]) => ({
      status,
      count,
    })
  );

  // ---------------------------------------------
  // PAGE
  // ---------------------------------------------

  return (
    <div className="analytics-page">

      {/* HEADER */}

      <div className="analytics-heading">
        <div>
          <h2>Risk Analytics</h2>
          <p>
            Understand actual road safety patterns
            across the VNIT campus dataset.
          </p>
        </div>

        <span className="analytics-period">
          Live dataset analysis
        </span>
      </div>

      {/* STATISTICS */}

      <div className="analytics-stats">

        <div className="card analytics-stat">
          <Activity />

          <div>
            <span>Average Risk Score</span>

            <h3>
              {Number(averageRisk).toFixed(2)}
              <small> / 100</small>
            </h3>

            <p>Actual dataset average</p>
          </div>
        </div>

        <div className="card analytics-stat">
          <AlertTriangle />

          <div>
            <span>High Risk Segments</span>

            <h3>{formatNumber(highRisk)}</h3>

            <p>
              {highRiskPercentage}% of total segments
            </p>
          </div>
        </div>

        <div className="card analytics-stat">
          <TrendingUp />

          <div>
            <span>Total Road Segments</span>

            <h3>{formatNumber(totalSegments)}</h3>

            <p>Mapped road segments</p>
          </div>
        </div>

        <div className="card analytics-stat">
          <MapPinned />

          <div>
            <span>Verification Required</span>

            <h3>{formatNumber(verificationRequired)}</h3>

            <p>Require field verification</p>
          </div>
        </div>

      </div>

      {/* CHARTS */}

      <div className="analytics-chart-grid">

        {/* RISK DISTRIBUTION */}

        <div className="card analytics-chart-card">

          <div className="analytics-card-heading">
            <div>
              <h3>Risk Distribution</h3>
              <p>
                Actual road segment classification
              </p>
            </div>
          </div>

          <div className="analytics-chart analytics-pie-chart">

            <ResponsiveContainer width="100%" height="100%">

              <PieChart>

                <Pie
                  data={distributionData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={58}
                  outerRadius={88}
                  paddingAngle={3}
                >

                  {distributionData.map((entry) => (
                    <Cell
                      key={entry.name}
                      fill={entry.color}
                    />
                  ))}

                </Pie>

                <Tooltip
                  contentStyle={tooltipStyle}
                />

              </PieChart>

            </ResponsiveContainer>

          </div>

          <div className="analytics-legend">

            {distributionData.map((item) => (

              <div key={item.name}>

                <span>
                  <i
                    style={{
                      background: item.color,
                    }}
                  />

                  {item.name}
                </span>

                <strong>
                  {formatNumber(item.value)}
                </strong>

              </div>

            ))}

          </div>
        </div>

        {/* ACCESS STATUS */}

        <div className="card analytics-chart-card">

          <div className="analytics-card-heading">
            <div>
              <h3>Road Access Status</h3>
              <p>
                Actual access classification from dataset
              </p>
            </div>
          </div>

          <div className="analytics-chart analytics-zone-chart">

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
                  stroke="#253342"
                  strokeDasharray="4 4"
                  horizontal={false}
                />

                <XAxis
                  type="number"
                  stroke="#91a0b2"
                  fontSize={10}
                />

                <YAxis
                  type="category"
                  dataKey="status"
                  stroke="#91a0b2"
                  fontSize={9}
                  width={115}
                  tickFormatter={(value) =>
                    value.length > 18
                      ? value.slice(0, 16) + "..."
                      : value
                  }
                />

                <Tooltip
                  contentStyle={tooltipStyle}
                />

                <Bar
                  dataKey="count"
                  name="Road Segments"
                  fill="#55a7ff"
                  radius={[0, 5, 5, 0]}
                  barSize={17}
                />

              </BarChart>

            </ResponsiveContainer>

          </div>
        </div>

      </div>

      {/* HIGH RISK SEGMENTS */}

      <div className="card analytics-chart-card analytics-zone-card">

        <div className="analytics-card-heading">
          <div>
            <h3>High Risk Road Segments</h3>
            <p>
              Actual high-risk records retrieved from backend
            </p>
          </div>
        </div>

        <div className="risk-zone-list">

          {highRiskSegments.length > 0 ? (

            highRiskSegments.map((segment, index) => (

              <div
                className="risk-zone-item"
                key={segment.segment_id || index}
              >

                <div className="risk-zone-icon">
                  <AlertTriangle size={18} />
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

                  <p>
                    Access: {segment.access_status || "Unknown"}
                  </p>

                </div>

                <div className="risk-zone-score">

                  <strong>
                    {segment.risk_score ?? "N/A"}
                  </strong>

                  <span className="risk-badge red">
                    High Risk
                  </span>

                </div>

              </div>

            ))

          ) : (

            <p>
              No high-risk road segments found.
            </p>

          )}

        </div>

      </div>

      {/* DATA QUALITY NOTE */}

      <p className="analytics-disclaimer">
        Analytics are calculated from the current VNIT road-risk
        dataset. Historical trend and zone-wise analysis are not
        displayed because historical observations and verified
        zone labels are not currently available. Insufficient
        data must not be interpreted as a safe road.
      </p>

    </div>
  );
}
