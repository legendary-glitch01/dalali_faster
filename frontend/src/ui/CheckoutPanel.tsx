import type { FormEvent } from 'react';
import type { CheckoutDraft, CheckoutResult, ListingSummary } from '../types';

interface CheckoutPanelProps {
  selectedListing: ListingSummary | null;
  draft: CheckoutDraft;
  onChange: (field: keyof CheckoutDraft, value: string | number) => void;
  onSubmit: () => void;
  loading: boolean;
  result: CheckoutResult | null;
}

export default function CheckoutPanel({ selectedListing, draft, onChange, onSubmit, loading, result }: CheckoutPanelProps) {
  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    onSubmit();
  };

  return (
    <section className="panel" aria-label="Secure checkout state">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Secure checkout</p>
          <h2>Draft your payment intent</h2>
        </div>
        <span className="status-pill">{loading ? 'Sending…' : 'Ready'}</span>
      </div>
      <form className="checkout-form" onSubmit={handleSubmit}>
        <div className="form-grid">
          <label>
            <span>Selected listing</span>
            <input value={selectedListing?.title ?? '—'} readOnly />
          </label>
          <label>
            <span>Amount (TZS)</span>
            <input
              type="number"
              value={draft.amount}
              onChange={(event) => onChange('amount', Number(event.target.value))}
              min="0"
            />
          </label>
          <label>
            <span>Buyer name</span>
            <input value={draft.buyerName} onChange={(event) => onChange('buyerName', event.target.value)} />
          </label>
          <label>
            <span>Email</span>
            <input type="email" value={draft.email} onChange={(event) => onChange('email', event.target.value)} />
          </label>
          <label className="full-width">
            <span>Note</span>
            <textarea value={draft.note} onChange={(event) => onChange('note', event.target.value)} rows={3} />
          </label>
        </div>
        <p className="helper-text">
          No card details are stored locally. The checkout draft stays in the session and only the minimal payment metadata is sent to the payments API.
        </p>
        <button className="button button-primary" type="submit" disabled={loading}>
          {loading ? 'Preparing…' : 'Send to payments'}
        </button>
        {result && (
          <div className={`result-box ${result.success ? 'result-success' : 'result-error'}`}>
            {result.success ? result.message ?? 'Checkout draft accepted.' : result.error ?? 'Checkout failed.'}
          </div>
        )}
      </form>
    </section>
  );
}
