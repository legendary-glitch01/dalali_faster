import type { ListingSummary } from '../types';

interface MapPanelProps {
  selectedRegion: string;
  onSelectRegion: (value: string) => void;
  listings: ListingSummary[];
}

const regions = ['Dar es Salaam', 'Arusha', 'Dodoma'];

export default function MapPanel({ selectedRegion, onSelectRegion, listings }: MapPanelProps) {
  return (
    <section className="panel panel-map" aria-label="Live market map">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Reactive market map</p>
          <h2>Choose a region</h2>
        </div>
        <span className="status-pill">{listings.length} listings</span>
      </div>
      <div className="map-grid">
        <div className="map-card">
          <div className="map-dot" />
          <div className="map-copy">
            <h3>{selectedRegion}</h3>
            <p>
              {listings.filter((listing) => listing.region === selectedRegion).length} active opportunities are currently visible for this region.
            </p>
          </div>
        </div>
        <div className="region-list" role="list">
          {regions.map((region) => (
            <button
              key={region}
              className={`region-chip ${region === selectedRegion ? 'region-chip-active' : ''}`}
              onClick={() => onSelectRegion(region)}
            >
              {region}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
