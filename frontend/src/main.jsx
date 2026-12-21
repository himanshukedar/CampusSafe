
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";

import "./styles/global.css";
import "./styles/layout.css";
import "./styles/dashboard.css";
import "leaflet/dist/leaflet.css";
import "./styles/map.css";
import "./styles/route.css";
import "./styles/hazard.css";
import "./styles/analytics.css";
import "./styles/admin.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
