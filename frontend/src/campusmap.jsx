
import { useEffect, useState } from "react";

import {
  MapContainer,
  TileLayer,
  GeoJSON,
  useMap,
} from "react-leaflet";

import L from "leaflet";

const API_URL = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

const FILTERS = [
  { id: "unverified", label: "Unverified", color: "#f59e0b" },
  { id: "restricted", label: "Restricted", color: "#ef4444" },
  { id: "high", label: "High Risk", color: "#dc2626" },
  { id: "medium", label: "Medium Risk", color: "#eab308" },
  { id: "low", label: "Low Risk", color: "#22c55e" },
  { id: "insufficient", label: "Insufficient Data", color: "#94a3b8" },
];

function getRoadCategory(feature) {
  const p = feature?.properties || {};

  const access = String(p.access_status || "").toLowerCase();
  const risk = String(p.risk_category || "").toLowerCase();

  if (access.includes("restricted")) return "restricted";

  if (
    access.includes("unverified") ||
    access.includes("needs verification") ||
    access.includes("conflicting")
  ) {
    return "unverified";
  }

  if (risk === "high") return "high";
  if (risk === "medium") return "medium";
  if (risk === "low") return "low";

  return "insufficient";
}

function getRoadStyle(feature) {
  const category = getRoadCategory(feature);

  const styles = {
    unverified: {
      color: "#f59e0b",
      weight: 3,
      opacity: 0.95,
      dashArray: "6 5",
    },
    restricted: {
      color: "#ef4444",
      weight: 3,
      opacity: 0.95,
      dashArray: "7 5",
    },
    high: {
      color: "#dc2626",
      weight: 4,
      opacity: 0.95,
    },
    medium: {
      color: "#eab308",
      weight: 3,
      opacity: 0.9,
    },
    low: {
      color: "#22c55e",
      weight: 3,
      opacity: 0.9,
    },
    insufficient: {
      color: "#94a3b8",
      weight: 2,
      opacity: 0.75,
      dashArray: "3 5",
    },
  };

  return styles[category];
}

function FitMap({ data }) {
  const map = useMap();

  useEffect(() => {
    if (!data) return;

    const layer = L.geoJSON(data);
    const bounds = layer.getBounds();

    if (bounds.isValid()) {
      map.fitBounds(bounds, {
        padding: [30, 30],
        maxZoom: 17,
      });
    }
  }, [data, map]);

  return null;
}

function onEachRoadFeature(feature, layer) {
  const p = feature?.properties || {};

  const details = [
    ["Segment ID", p.segment_id || "Unknown"],
    ["Risk Category", p.risk_category || "Unknown"],
    ["Risk Score", p.risk_score ?? "N/A"],
    ["Access Status", p.access_status || "Unknown"],
    ["Data Confidence", p.data_confidence || "Unknown"],
    [
      "Field Verification",
      p.field_verification_required || "Unknown",
    ],
  ];

  const content = document.createElement("div");
  content.style.minWidth = "190px";
  content.style.lineHeight = "1.7";

  const heading = document.createElement("strong");
  heading.textContent = details[0][1];
  content.appendChild(heading);

  const separator = document.createElement("hr");
  content.appendChild(separator);

  details.slice(1).forEach(([label, value]) => {
    const line = document.createElement("div");
    const strong = document.createElement("strong");
    strong.textContent = `${label}: `;
    line.appendChild(strong);
    line.appendChild(document.createTextNode(String(value)));
    content.appendChild(line);
  });

  layer.bindPopup(content);
}

export default function CampusMap() {
  const [campusData, setCampusData] = useState(null);
  const [roadData, setRoadData] = useState(null);
  const [error, setError] = useState("");

  const [visibleLayers, setVisibleLayers] = useState({
    unverified: true,
    restricted: true,
    high: true,
    medium: true,
    low: true,
    insufficient: true,
  });

  useEffect(() => {
    let cancelled = false;

    async function loadMapData() {
      try {
        const [campusResponse, roadsResponse] =
          await Promise.all([
            fetch("/data/campus.geojson"),
            fetch(`${API_URL}/api/map/roads`),
          ]);

        if (!campusResponse.ok) {
          throw new Error(
            `Campus map loading failed: ${campusResponse.status}`
          );
        }

        if (!roadsResponse.ok) {
          throw new Error(
            `Road risk API failed: ${roadsResponse.status}`
          );
        }

        const [campusGeoJSON, roadsGeoJSON] =
          await Promise.all([
            campusResponse.json(),
            roadsResponse.json(),
          ]);

        if (!cancelled) {
          setCampusData(campusGeoJSON);
          setRoadData(roadsGeoJSON);
        }
      } catch (err) {
        if (!cancelled) setError(err.message);
      }
    }

    loadMapData();

    return () => {
      cancelled = true;
    };
  }, []);

  function toggleLayer(id) {
    setVisibleLayers((previous) => ({
      ...previous,
      [id]: !previous[id],
    }));
  }

  function showAll() {
    setVisibleLayers(
      Object.fromEntries(FILTERS.map((item) => [item.id, true]))
    );
  }

  function hideAll() {
    setVisibleLayers(
      Object.fromEntries(FILTERS.map((item) => [item.id, false]))
    );
  }

  if (error) {
    return (
      <div className="map-error">
        <h3>Unable to load campus map</h3>
        <p>{error}</p>
        <small>Check that FastAPI is running.</small>
      </div>
    );
  }

  if (!campusData || !roadData) {
    return (
      <div className="map-loading">
        Loading campus map and road risk data...
      </div>
    );
  }

  const combinedData = {
    type: "FeatureCollection",
    features: [
      ...(campusData.features || []),
      ...(roadData.features || []),
    ],
  };

  const filterKey = FILTERS
    .filter((item) => visibleLayers[item.id])
    .map((item) => item.id)
    .join("-");

  return (
    <div className="campus-map-wrapper">

      <div className="map-layer-controls">
        <div className="map-layer-heading">
          <strong>Road Layers</strong>

          <div>
            <button type="button" onClick={showAll}>
              Show All
            </button>

            <button type="button" onClick={hideAll}>
              Hide All
            </button>
          </div>
        </div>

        <div className="map-layer-options">
          {FILTERS.map((item) => (
            <label key={item.id} className="map-layer-option">
              <input
                type="checkbox"
                checked={visibleLayers[item.id]}
                onChange={() => toggleLayer(item.id)}
              />

              <span
                className="map-layer-color"
                style={{ background: item.color }}
              />

              {item.label}
            </label>
          ))}
        </div>
      </div>

      <MapContainer
        center={[21.12, 79.05]}
        zoom={16}
        scrollWheelZoom={true}
        style={{
          width: "100%",
          height: "100%",
        }}
      >
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        />

        <GeoJSON
          key="campus-features"
          data={campusData}
          style={(feature) => {
            const properties = feature?.properties || {};

            if (properties.building) {
              return {
                color: "#3b82f6",
                weight: 2,
                fillColor: "#60a5fa",
                fillOpacity: 0.4,
              };
            }

            return {
              color: "#16a34a",
              weight: 2,
              opacity: 0.85,
            };
          }}
        />

        <GeoJSON
          key={`risk-roads-${filterKey}`}
          data={roadData}
          filter={(feature) =>
            visibleLayers[getRoadCategory(feature)]
          }
          style={getRoadStyle}
          onEachFeature={onEachRoadFeature}
        />

        <FitMap data={combinedData} />
      </MapContainer>

      <div className="map-custom-legend">
        <strong>Road Risk Legend</strong>

        {FILTERS.map((item) => (
          <div key={item.id}>
            <span style={{ background: item.color }} />
            {item.label}
          </div>
        ))}

        <small>
          Classifications are based on available dataset information,
          not field-confirmed safety.
        </small>
      </div>

    </div>
  );
}
