function formatScore(value) {
  const safeValue = Number.isFinite(Number(value)) ? Number(value) : 0;
  return Math.max(0, Math.min(100, Math.round(safeValue)));
}

export default function ScoreCard({ label, value }) {
  const score = formatScore(value);

  return (
    <article className="card score-card">
      <p className="score-label">{label}</p>
      <h3>{score}</h3>
      <p className="score-max">/ 100</p>
      <div className="meter-track" role="presentation">
        <span className="meter-fill" style={{ width: `${score}%` }} />
      </div>
    </article>
  );
}
