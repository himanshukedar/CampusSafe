
import { useEffect, useState } from "react";

import {
  MapPin,
  Navigation,
  Route,
  Clock,
  ShieldCheck,
  AlertTriangle,
  ArrowRight,
  Footprints,
  RefreshCw,
  LoaderCircle,
  Info,
} from "lucide-react";

import {
  MapContainer,
  TileLayer,
  Polyline,
  CircleMarker,
  Popup,
} from "react-leaflet";


// --------------------------------------------------
// API CONFIG
// --------------------------------------------------

const API_BASE = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");


// --------------------------------------------------
// HELPERS
// --------------------------------------------------

function formatDistance(metres) {
  if (metres >= 1000) {
    return `${(metres / 1000).toFixed(2)} km`;
  }

  return `${Math.round(metres)} m`;
}


function getRouteRiskLabel(score) {
  if (score === null || score === undefined) {
    return "Insufficient Data";
  }

  if (score >= 70) return "High Risk";
  if (score >= 40) return "Medium Risk";

  return "Lower Recorded Risk";
}


function getRouteRiskColor(score) {
  if (score === null || score === undefined) {
    return "yellow";
  }

  if (score >= 70) return "red";
  if (score >= 40) return "yellow";

  return "green";
}


// --------------------------------------------------
// SEGMENT STYLE
// --------------------------------------------------

function getSegmentStyle(segment) {
  const access = String(
    segment.access_status || ""
  ).toLowerCase();

  const category = String(
    segment.risk_category || ""
  ).toLowerCase();

  // Restricted access
  if (access.includes("restricted")) {
    return {
      color: "#ef4444",
      weight: 6,
      opacity: 1,
      dashArray: "7 5",
    };
  }

  // Unverified access
  if (
    access.includes("unverified") ||
    access.includes("needs verification") ||
    access.includes("conflicting")
  ) {
    return {
      color: "#f59e0b",
      weight: 6,
      opacity: 1,
      dashArray: "6 5",
    };
  }

  // Risk categories
  if (category === "high") {
    return {
      color: "#dc2626",
      weight: 6,
      opacity: 1,
    };
  }

  if (category === "medium") {
    return {
      color: "#eab308",
      weight: 5,
      opacity: 1,
    };
  }

  if (category === "low") {
    return {
      color: "#22c55e",
      weight: 5,
      opacity: 1,
    };
  }

  return {
    color: "#94a3b8",
    weight: 5,
    opacity: 0.9,
    dashArray: "3 5",
  };
}


// --------------------------------------------------
// ROUTE MAP
// --------------------------------------------------

function RouteMap({ route }) {
  const coordinates = route?.geometry?.coordinates || [];
  const segments = route?.segments || [];

  if (coordinates.length < 2) {
    return (
      <div className="route-map-placeholder">
        Route map is unavailable.
      </div>
    );
  }

  const positions = coordinates.map(
    ([longitude, latitude]) => [
      latitude,
      longitude,
    ]
  );

  const start = positions[0];
  const end = positions[positions.length - 1];

  return (
    <div
      className="route-map-container"
      style={{
        height: "420px",
        width: "100%",
        overflow: "hidden",
        borderRadius: "14px",
      }}
    >

      <MapContainer
        key={`${route.source}-${route.destination}-${coordinates.length}`}
        bounds={positions}
        boundsOptions={{
          padding: [35, 35],
        }}
        scrollWheelZoom={true}
        style={{
          height: "100%",
          width: "100%",
          background: "#101720",
        }}
      >

        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {/* Individual road segments */}

        {segments.map((segment, index) => {

          const segmentPositions = [
            positions[index],
            positions[index + 1],
          ];

          if (
            !segmentPositions[0] ||
            !segmentPositions[1]
          ) {
            return null;
          }

          const style = getSegmentStyle(segment);

          return (
            <Polyline
              key={`${segment.from_node}-${segment.to_node}-${index}`}
              positions={segmentPositions}
              pathOptions={style}
            >

              <Popup>

                <div
                  style={{
                    minWidth: "190px",
                    lineHeight: "1.7",
                  }}
                >

                  <strong>
                    Route Segment {index + 1}
                  </strong>

                  <hr />

                  <b>Distance:</b>{" "}
                  {segment.distance_m} m

                  <br />

                  <b>Risk Score:</b>{" "}
                  {segment.risk_score ?? "N/A"}

                  <br />

                  <b>Risk Category:</b>{" "}
                  {segment.risk_category || "Unknown"}

                  <br />

                  <b>Access Status:</b>{" "}
                  {segment.access_status || "Unknown"}

                  <br />

                  <b>Evidence Coverage:</b>{" "}
                  {segment.evidence_coverage_pct ?? "N/A"}%

                </div>

              </Popup>

            </Polyline>
          );

        })}


        {/* Start marker */}

        <CircleMarker
          center={start}
          radius={8}
          pathOptions={{
            color: "#ffffff",
            fillColor: "#39cf91",
            fillOpacity: 1,
            weight: 2,
          }}
        >
          <Popup>
            Starting Point: {route.source}
          </Popup>
        </CircleMarker>


        {/* Destination marker */}

        <CircleMarker
          center={end}
          radius={8}
          pathOptions={{
            color: "#ffffff",
            fillColor: "#f16f76",
            fillOpacity: 1,
            weight: 2,
          }}
        >
          <Popup>
            Destination: {route.destination}
          </Popup>
        </CircleMarker>

      </MapContainer>


      {/* MAP LEGEND */}

      <div className="route-segment-legend">

        <div>
          <span style={{ background: "#22c55e" }} />
          Access indicated / Low Risk
        </div>

        <div>
          <span style={{ background: "#f59e0b" }} />
          Unverified
        </div>

        <div>
          <span style={{ background: "#ef4444" }} />
          High Risk / Restricted
        </div>

        <div>
          <span style={{ background: "#eab308" }} />
          Medium Risk
        </div>

        <div>
          <span style={{ background: "#94a3b8" }} />
          Insufficient Data
        </div>

      </div>

    </div>
  );
}


// --------------------------------------------------
// ROUTE CARD
// --------------------------------------------------

function RouteCard({
  title,
  route,
  type,
  selected,
  onSelect,
}) {

  if (!route) {
    return (
      <div className="card route-result-card">
        <h3>{title}</h3>
        <p>
          No connected route is available for this option.
        </p>
      </div>
    );
  }

  const risk = route.average_recorded_risk_score;

  const riskLabel = getRouteRiskLabel(risk);
  const riskColor = getRouteRiskColor(risk);

  return (
    <div
      className={`card route-result-card ${
        selected ? "recommended" : ""
      }`}
      style={{
        border: selected
          ? "1px solid var(--accent)"
          : undefined,
      }}
    >

      {selected && (
        <div className="recommended-label">
          <ShieldCheck size={13} />
          Selected Route
        </div>
      )}

      <h3>{title}</h3>

      <p>
        {type === "shortest"
          ? "Route with minimum calculated distance."
          : "Route with minimum distance-weighted recorded risk cost."}
      </p>

      <div className="route-metrics">

        <div>
          <Route size={17} />

          <strong>
            {formatDistance(route.distance_m)}
          </strong>

          <span>Distance</span>
        </div>

        <div>
          <Clock size={17} />

          <strong>
            {route.estimated_walk_minutes} min
          </strong>

          <span>Walking Time</span>
        </div>

        <div>
          <AlertTriangle size={17} />

          <strong>
            {risk !== null && risk !== undefined
              ? `${risk}/100`
              : "N/A"}
          </strong>

          <span>Recorded Risk</span>
        </div>

      </div>

      <div className={`route-risk-label ${riskColor}`}>
        <span />
        {riskLabel}
      </div>

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          gap: "12px",
          marginTop: "16px",
          fontSize: "13px",
          color: "var(--text-secondary)",
        }}
      >

        <span>
          Confirmed edges: {route.confirmed_edges}
        </span>

        <span>
          Unverified edges: {route.unverified_edges}
        </span>

      </div>

      <button
        className="btn btn-primary"
        style={{
          width: "100%",
          marginTop: "18px",
          justifyContent: "center",
        }}
        onClick={onSelect}
      >
        <MapPin size={15} />
        View This Route
      </button>

    </div>
  );
}


// --------------------------------------------------
// MAIN COMPONENT
// --------------------------------------------------

export default function RoutePlanner() {

  const [locations, setLocations] = useState([]);

  const [source, setSource] = useState(
    "bajaj_nagar_gate"
  );

  const [destination, setDestination] = useState(
    "north_gate"
  );

  const [preference, setPreference] = useState(
    "shortest"
  );

  const [routeData, setRouteData] = useState(null);

  const [selectedRoute, setSelectedRoute] = useState(
    "shortest"
  );

  const [loadingLocations, setLoadingLocations] = useState(true);

  const [loadingRoutes, setLoadingRoutes] = useState(false);

  const [error, setError] = useState("");

  const [locationError, setLocationError] = useState("");

  const [searched, setSearched] = useState(false);


  // --------------------------------------------------
  // LOAD LOCATIONS
  // --------------------------------------------------

  useEffect(() => {

    let cancelled = false;

    const fetchLocations = async () => {

      try {

        setLoadingLocations(true);
        setLocationError("");

        const response = await fetch(
          `${API_BASE}/api/routes/locations`
        );

        if (!response.ok) {
          throw new Error(
            "Unable to load campus locations."
          );
        }

        const data = await response.json();

        const availableLocations = (
          data.locations || []
        ).filter(
          (location) => location.node_available
        );

        if (!cancelled) {

          setLocations(availableLocations);

          if (
            !availableLocations.some(
              (location) => location.id === source
            )
          ) {
            setSource(
              availableLocations[0]?.id || ""
            );
          }

          if (
            !availableLocations.some(
              (location) => location.id === destination
            )
          ) {
            setDestination(
              availableLocations[
                availableLocations.length - 1
              ]?.id || ""
            );
          }

        }

      } catch (err) {

        if (!cancelled) {
          setLocationError(err.message);
        }

      } finally {

        if (!cancelled) {
          setLoadingLocations(false);
        }

      }

    };

    fetchLocations();

    return () => {
      cancelled = true;
    };

  }, []);


  // --------------------------------------------------
  // CALCULATE ROUTES
  // --------------------------------------------------

  const handleSearch = async () => {

    if (!source || !destination) {
      setError(
        "Please select both locations."
      );
      return;
    }

    if (source === destination) {
      setError(
        "Source and destination cannot be the same."
      );
      return;
    }

    try {

      setLoadingRoutes(true);

      setError("");
      setRouteData(null);
      setSearched(false);

      const params = new URLSearchParams({
        source,
        destination,
      });

      const response = await fetch(
        `${API_BASE}/api/routes/calculate?${params.toString()}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to calculate route."
        );
      }

      setRouteData(data);

      setSelectedRoute(preference);

      setSearched(true);

    } catch (err) {

      setError(err.message);

    } finally {

      setLoadingRoutes(false);

    }

  };


  // --------------------------------------------------
  // RESET
  // --------------------------------------------------

  const handleReset = () => {

    setSource("bajaj_nagar_gate");

    setDestination("north_gate");

    setPreference("shortest");

    setSelectedRoute("shortest");

    setRouteData(null);

    setSearched(false);

    setError("");

  };


  // --------------------------------------------------
  // CURRENT SELECTED ROUTE
  // --------------------------------------------------

  const currentRoute =
    selectedRoute === "shortest"
      ? routeData?.shortest_route
      : routeData?.lowest_risk_route;


  // --------------------------------------------------
  // UI
  // --------------------------------------------------

  return (

    <div className="route-planner-page">

      {/* HEADER */}

      <div className="route-page-header">

        <div>

          <div className="welcome-label">
            <Navigation size={15} />
            SMART ROUTE INTELLIGENCE
          </div>

          <h1>Route Planner</h1>

          <p>
            Calculate campus walking routes using the VNIT
            risk-enriched road network.
          </p>

        </div>

        <div className="route-header-status">
          <Footprints size={17} />
          Walking Mode
        </div>

      </div>


      {/* SEARCH CARD */}

      <div className="card route-search-card">

        <div className="route-search-heading">

          <div>
            <h3>Plan Your Journey</h3>

            <p>
              Select your starting point and destination.
            </p>
          </div>

          <Route size={22} />

        </div>


        {loadingLocations ? (

          <p>Loading VNIT locations...</p>

        ) : locationError ? (

          <p style={{ color: "var(--danger, #f16f76)" }}>
            {locationError}
          </p>

        ) : (

          <div className="route-form-grid">

            <div className="route-field">

              <label>
                <span className="source-dot" />
                Starting Point
              </label>

              <select
                className="select"
                value={source}
                onChange={(e) => {
                  setSource(e.target.value);
                  setSearched(false);
                  setRouteData(null);
                  setError("");
                }}
              >

                {locations.map((location) => (
                  <option
                    key={location.id}
                    value={location.id}
                  >
                    {location.name}
                  </option>
                ))}

              </select>

            </div>


            <div className="route-field">

              <label>
                <span className="destination-dot" />
                Destination
              </label>

              <select
                className="select"
                value={destination}
                onChange={(e) => {
                  setDestination(e.target.value);
                  setSearched(false);
                  setRouteData(null);
                  setError("");
                }}
              >

                {locations.map((location) => (
                  <option
                    key={location.id}
                    value={location.id}
                  >
                    {location.name}
                  </option>
                ))}

              </select>

            </div>

          </div>

        )}


        {/* PREFERENCE */}

        <div className="route-preference">

          <label>Route Preference</label>

          <div className="route-preference-options">

            <button
              type="button"
              className={`preference-option ${
                preference === "lowest_risk"
                  ? "selected"
                  : ""
              }`}
              onClick={() => {
                setPreference("lowest_risk");
                setSelectedRoute("lowest_risk");
              }}
            >
              <ShieldCheck size={17} />
              Lowest Risk
            </button>


            <button
              type="button"
              className={`preference-option ${
                preference === "shortest"
                  ? "selected"
                  : ""
              }`}
              onClick={() => {
                setPreference("shortest");
                setSelectedRoute("shortest");
              }}
            >
              <Clock size={17} />
              Shortest Route
            </button>

          </div>

        </div>


        {/* ACTIONS */}

        <div className="route-form-actions">

          <button
            className="btn btn-primary"
            onClick={handleSearch}
            disabled={
              loadingRoutes || loadingLocations
            }
          >

            {loadingRoutes ? (
              <LoaderCircle
                size={16}
                className="route-loading-icon"
              />
            ) : (
              <Navigation size={16} />
            )}

            {loadingRoutes
              ? "Calculating..."
              : "Find Routes"}

          </button>


          <button
            className="btn"
            onClick={handleReset}
          >
            <RefreshCw size={15} />
            Reset
          </button>

        </div>


        {error && (

          <div className="route-demo-warning">
            <AlertTriangle size={16} />
            {error}
          </div>

        )}

      </div>


      {/* RESULTS */}

      {searched && routeData && (

        <div className="route-results">

          <div className="route-results-heading">

            <div>

              <h3>Calculated Route Options</h3>

              <p>
                {routeData.shortest_route?.source ||
                  routeData.lowest_risk_route?.source}

                {" "}

                <ArrowRight size={13} />

                {" "}

                {routeData.shortest_route?.destination ||
                  routeData.lowest_risk_route?.destination}
              </p>

            </div>

            <span className="demo-label">
              LIVE GRAPH ROUTING
            </span>

          </div>


          {/* ROUTE CARDS */}

          <div className="route-results-grid">

            <RouteCard
              title="Shortest Route"
              route={routeData.shortest_route}
              type="shortest"
              selected={
                selectedRoute === "shortest"
              }
              onSelect={() => {
                setSelectedRoute("shortest");
              }}
            />


            <RouteCard
              title="Lowest Risk Route"
              route={routeData.lowest_risk_route}
              type="lowest_risk"
              selected={
                selectedRoute === "lowest_risk"
              }
              onSelect={() => {
                setSelectedRoute("lowest_risk");
              }}
            />

          </div>


          {/* CURRENT SELECTED ROUTE */}

          {currentRoute && (

            <>

              {/* VERIFICATION WARNING */}

              {currentRoute.field_verification_required && (

                <div className="route-demo-warning">

                  <AlertTriangle size={17} />

                  <div>

                    <strong>
                      Field Verification Required
                    </strong>

                    <p>
                      This route contains unverified access
                      edges. It is a provisional navigation
                      candidate, not a verified safe route.
                    </p>

                  </div>

                </div>

              )}


              {/* ROUTE MAP */}

              <div className="card route-map-card">

                <div className="route-search-heading">

                  <div>

                    <h3>Route Visualization</h3>

                    <p>
                      Individual segments display their
                      recorded access and risk classifications.
                    </p>

                  </div>

                  <MapPin size={21} />

                </div>

                <RouteMap route={currentRoute} />

              </div>


              {/* ROUTE DETAILS */}

              <div className="card route-search-card">

                <h3>Route Details</h3>

                <div className="route-details-grid">

                  <div>
                    <span>Distance</span>

                    <strong>
                      {formatDistance(
                        currentRoute.distance_m
                      )}
                    </strong>
                  </div>


                  <div>
                    <span>Walking Time</span>

                    <strong>
                      {currentRoute.estimated_walk_minutes} min
                    </strong>
                  </div>


                  <div>
                    <span>Graph Nodes</span>

                    <strong>
                      {currentRoute.node_count}
                    </strong>
                  </div>


                  <div>
                    <span>Risk Cost</span>

                    <strong>
                      {currentRoute.risk_cost}
                    </strong>
                  </div>


                  <div>
                    <span>Confirmed Access Edges</span>

                    <strong>
                      {currentRoute.confirmed_edges}
                    </strong>
                  </div>


                  <div>
                    <span>Unverified Edges</span>

                    <strong>
                      {currentRoute.unverified_edges}
                    </strong>
                  </div>

                </div>


                <div
                  style={{
                    display: "flex",
                    alignItems: "flex-start",
                    gap: "8px",
                    marginTop: "18px",
                    color: "var(--text-secondary)",
                    fontSize: "13px",
                    lineHeight: 1.6,
                  }}
                >

                  <Info
                    size={16}
                    style={{
                      flexShrink: 0,
                      marginTop: "2px",
                    }}
                  />

                  <span>
                    {currentRoute.risk_score_note}
                  </span>

                </div>

              </div>

            </>

          )}

        </div>

      )}


      {/* EMPTY STATE */}

      {!searched && !loadingLocations && (

        <div className="card route-empty-state">

          <div className="route-empty-icon">
            <MapPin size={28} />
          </div>

          <h3>Your journey starts here</h3>

          <p>
            Select a VNIT starting point and destination.
            Click Find Routes to calculate actual graph-based
            walking routes.
          </p>

        </div>

      )}

    </div>

  );

}
