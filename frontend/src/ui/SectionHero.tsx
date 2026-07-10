export default function SectionHero() {
  return (
    <section className="hero-panel" aria-label="Platform hero section">
      <div className="hero-copy">
        <span className="hero-badge">Digital Faster</span>
        <h1>Emerald-speed property deals for Tanzania</h1>
        <p>
          Discover homes, pay securely, and generate listings with AI trust—built for modern dalalis across Dar,
          Arusha, and Dodoma.
        </p>
        <div className="hero-actions">
          <a className="button button-primary" href="/listings/">
            Browse Listings
          </a>
          <a className="button button-secondary" href="/ai/chat/">
            Try AI Assistant
          </a>
        </div>
      </div>
      <div className="hero-card">
        <div className="hero-card-top">
          <span>Trusted Escrow</span>
          <strong>Zero scams, fast confirmations</strong>
        </div>
        <div className="hero-card-list">
          <div>
            <p>Live deals</p>
            <strong>42+</strong>
          </div>
          <div>
            <p>AI Listings</p>
            <strong>17</strong>
          </div>
          <div>
            <p>Verified dalalis</p>
            <strong>99%</strong>
          </div>
        </div>
      </div>
    </section>
  );
}
