export default function PanelList({ title, items, variant = 'default' }) {
  return (
    <section className={`card panel ${variant}`}>
      <h3>{title}</h3>
      {items?.length ? (
        <ul>
          {items.map((item, index) => (
            <li key={`${title}-${index}`}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="empty-copy">No items returned.</p>
      )}
    </section>
  );
}
