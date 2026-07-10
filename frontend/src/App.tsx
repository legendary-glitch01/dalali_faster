import { useEffect, useMemo, useState } from 'react';
import SectionHero from './ui/SectionHero';
import ListingGallery from './ui/ListingGallery';
import MapPanel from './ui/MapPanel';
import CheckoutPanel from './ui/CheckoutPanel';
import ChatPanel from './ui/ChatPanel';
import { fetchListings, submitCheckoutDraft } from './lib/api';
import type { CheckoutDraft, CheckoutResult, ListingSummary } from './types';

const defaultDraft: CheckoutDraft = {
  amount: 250000,
  buyerName: '',
  email: '',
  note: 'Interested in a secure viewing and escrow setup.',
};

export default function App() {
  const [listings, setListings] = useState<ListingSummary[]>([]);
  const [selectedListingId, setSelectedListingId] = useState<string | null>(null);
  const [selectedRegion, setSelectedRegion] = useState('Dar es Salaam');
  const [draft, setDraft] = useState<CheckoutDraft>(defaultDraft);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<CheckoutResult | null>(null);

  useEffect(() => {
    void (async () => {
      try {
        const loaded = await fetchListings();
        setListings(loaded);
        if (!selectedListingId && loaded[0]) {
          setSelectedListingId(loaded[0].id);
          setSelectedRegion(loaded[0].region);
        }
      } catch (error) {
        console.error('Unable to load listings', error);
      }
    })();
  }, [selectedListingId]);

  const selectedListing = useMemo(
    () => listings.find((listing) => listing.id === selectedListingId) ?? null,
    [listings, selectedListingId],
  );

  const handleCheckoutSubmit = async () => {
    setLoading(true);
    setResult(null);
    try {
      const response = await submitCheckoutDraft(draft);
      setResult(response);
    } catch (error) {
      setResult({
        success: false,
        error: error instanceof Error ? error.message : 'Unable to send checkout draft.',
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <main>
      <SectionHero />
      <ListingGallery
        listings={listings}
        selectedListingId={selectedListingId}
        onSelectListing={(id) => {
          setSelectedListingId(id);
          const listing = listings.find((item) => item.id === id);
          if (listing) {
            setSelectedRegion(listing.region);
          }
        }}
      />
      <section className="dashboard-grid">
        <MapPanel selectedRegion={selectedRegion} onSelectRegion={setSelectedRegion} listings={listings} />
        <CheckoutPanel
          selectedListing={selectedListing}
          draft={draft}
          onChange={(field, value) => setDraft((current) => ({ ...current, [field]: value }))}
          onSubmit={handleCheckoutSubmit}
          loading={loading}
          result={result}
        />
        <ChatPanel />
      </section>
    </main>
  );
}
