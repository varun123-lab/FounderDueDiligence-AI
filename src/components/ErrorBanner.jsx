export default function ErrorBanner({ message, onDismiss }) {
  if (!message) return null;

  return (
    <section className="error-banner" role="alert" aria-live="assertive">
      <p>{message}</p>
      <button type="button" onClick={onDismiss}>
        Dismiss
      </button>
    </section>
  );
}
