
import {
  MapPin,
  Layers,
  Navigation,
  Info,
  Building2,
  Route,
} from "lucide-react";

import CampusMap from "../campusmap";

export default function CampusMapPage() {
  return (
    <div className="campus-map-page">

      <div className="map-page-header">
        <div>
          <div className="welcome-label">
            <MapPin size={15} />
            GEOSPATIAL INTELLIGENCE
          </div>

          <h1>Campus Map</h1>

          <p>
            Explore VNIT campus infrastructure, road risks
            and pedestrian access information.
          </p>
        </div>

        <div className="map-live-status">
          <span className="status-dot" />
          Live Backend Data
        </div>
      </div>

      <div className="map-info-grid">

        <div className="card map-info-card">
          <div className="map-info-icon">
            <Building2 size={20} />
          </div>
          <div>
            <span>Study Area</span>
            <h3>VNIT Nagpur</h3>
          </div>
        </div>

        <div className="card map-info-card">
          <div className="map-info-icon">
            <Route size={20} />
          </div>
          <div>
            <span>Road Segments</span>
            <h3>2,387</h3>
          </div>
        </div>

        <div className="card map-info-card">
          <div className="map-info-icon">
            <Layers size={20} />
          </div>
          <div>
            <span>Map Source</span>
            <h3>OpenStreetMap</h3>
          </div>
        </div>

      </div>

      <div className="card campus-map-container">

        <div className="campus-map-toolbar">
          <div>
            <h3>Campus Infrastructure & Risk Map</h3>
            <p>
              Road access classification and recorded risk visualization
            </p>
          </div>

          <div className="map-toolbar-label">
            <Navigation size={14} />
            Interactive Map
          </div>
        </div>

        <div className="campus-map-view">
          <CampusMap />
        </div>

        <div className="map-legend">
          <div className="map-legend-title">
            <Info size={15} />
            Map Information
          </div>

          <p>
            Select any road segment to inspect its recorded risk,
            access status and data confidence.
          </p>
        </div>

      </div>

      <div className="dashboard-footer-note">
        <Info size={14} />
        <span>
          Road classifications are based on available OpenStreetMap
          attributes and model-generated risk scores. Unverified
          segments must not be interpreted as confirmed safe roads.
        </span>
      </div>

    </div>
  );
}
