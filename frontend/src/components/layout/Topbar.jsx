
import {
  Search,
  Bell,
  ChevronDown,
  Menu,
  ShieldCheck,
} from "lucide-react";

export default function Topbar({
  title = "Overview",
  subtitle = "Campus road safety intelligence",
  onMenuClick,
}) {
  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className="mobile-menu-button"
          onClick={onMenuClick}
          aria-label="Open navigation"
        >
          <Menu size={21} />
        </button>

        <div className="topbar-heading">
          <h2>{title}</h2>
          <p>{subtitle}</p>
        </div>
      </div>

      <div className="topbar-right">
        <div className="topbar-search">
          <Search size={17} />
          <input
            type="search"
            placeholder="Search anything..."
            aria-label="Search"
          />
          <span className="search-shortcut">/</span>
        </div>

        <button
          className="topbar-icon-button"
          aria-label="Notifications"
          title="Notifications"
        >
          <Bell size={19} />
          <span className="notification-dot" />
        </button>

        <div className="topbar-divider" />

        <button className="profile-button">
          <div className="profile-avatar">
            <ShieldCheck size={19} />
          </div>

          <div className="profile-info">
            <span>Campus Admin</span>
            <small>Administrator</small>
          </div>

          <ChevronDown size={15} className="profile-chevron" />
        </button>
      </div>
    </header>
  );
}
