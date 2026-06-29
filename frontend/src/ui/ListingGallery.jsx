const items = [
  { title: 'Modern Dar es Salaam apartment', price: 'TZS 180,000', tag: 'Living', rating: '4.9' },
  { title: 'Ubungo eco-friendly home', price: 'TZS 280,000', tag: 'Family', rating: '4.8' },
  { title: 'Arusha city studio', price: 'TZS 120,000', tag: 'Budget', rating: '4.7' }
];

export default function ListingGallery() {
  return (
    <section className="listing-gallery" aria-label="Featured listings">
      <div className="section-header">
        <h2>Featured Properties</h2>
        <p>Emerald faster deals curated for Tanzanian buyers.</p>
      </div>
      <div className="listing-grid">
        {items.map((item) => (
          <article className="listing-card" key={item.title}>
            <div className="listing-media" />
            <div className="listing-content">
              <p className="listing-tag">{item.tag}</p>
              <h3>{item.title}</h3>
              <p className="listing-meta">{item.price} · ★ {item.rating}</p>
              <button className="button button-tertiary">View details</button>
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
