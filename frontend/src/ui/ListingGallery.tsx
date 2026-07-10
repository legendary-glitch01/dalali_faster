import type { ListingSummary } from '../types';

interface ListingGalleryProps {
  listings: ListingSummary[];
  selectedListingId: string | null;
  onSelectListing: (id: string) => void;
}

export default function ListingGallery({ listings, selectedListingId, onSelectListing }: ListingGalleryProps) {
  return (
    <section className="listing-gallery" aria-label="Featured listings">
      <div className="section-header">
        <div>
          <h2>Featured Properties</h2>
          <p>Emerald faster deals curated for Tanzanian buyers.</p>
        </div>
        <span className="status-pill">{listings.length} active</span>
      </div>
      <div className="listing-grid">
        {listings.map((item) => {
          const isSelected = item.id === selectedListingId;
          return (
            <article className={`listing-card ${isSelected ? 'listing-card-selected' : ''}`} key={item.id}>
              <div className="listing-media" />
              <div className="listing-content">
                <p className="listing-tag">{item.region}</p>
                <h3>{item.title}</h3>
                <p className="listing-meta">{item.price} · ★ {item.rating.toFixed(1)}</p>
                <p className="listing-meta">{item.type}</p>
                <button className="button button-tertiary" onClick={() => onSelectListing(item.id)}>
                  {isSelected ? 'Selected' : 'View details'}
                </button>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
