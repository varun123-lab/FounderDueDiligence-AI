export default function Layout({
  title,
  subtitle,
  actions,
  children,
  phase,
  canViewResults,
  onNavigate,
  demoMode,
  onToggleDemo
}) {
  return (
    <div className="app-shell">
      <nav className="top-nav card" aria-label="Primary">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true">
            FD
          </span>
          <div>
            <p className="brand-name">FounderDueDiligence</p>
            <p className="brand-sub">AI Diligence Engine</p>
          </div>
        </div>

        <div className="nav-controls">
          <div className="nav-tabs" role="tablist" aria-label="Dashboard Sections">
            <button
              type="button"
              className={`nav-tab ${phase === 'upload' ? 'active' : ''}`}
              onClick={() => onNavigate('upload')}
            >
              Analyze
            </button>
            <button
              type="button"
              className={`nav-tab ${phase === 'results' ? 'active' : ''}`}
              onClick={() => onNavigate('results')}
              disabled={!canViewResults}
            >
              Results
            </button>
          </div>

          <label className="demo-toggle" htmlFor="demoModeToggle" title="Quick demo with sample data">
            <input id="demoModeToggle" type="checkbox" checked={demoMode} onChange={(event) => onToggleDemo(event.target.checked)} />
            <span>Demo</span>
          </label>
        </div>
      </nav>

      <header className="app-header card" role="banner">
        <div className="header-content">
          <p className="eyebrow">FounderDueDiligence AI</p>
          <h1>{title}</h1>
          <p className="subtitle">{subtitle}</p>
        </div>
        {actions ? <div className="header-actions">{actions}</div> : null}
      </header>
      <main>{children}</main>
    </div>
  );
}
