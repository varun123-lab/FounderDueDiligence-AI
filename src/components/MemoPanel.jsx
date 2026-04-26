export default function MemoPanel({ memo }) {
  return (
    <section className="card memo-panel">
      <h3>Full Investment Memo</h3>
      <div className="memo-content">
        {memo ? memo : <p className="empty-copy">Memo not available.</p>}
      </div>
    </section>
  );
}
