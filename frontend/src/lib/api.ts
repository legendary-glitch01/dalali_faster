import type { AIChatPayload, AIChatResponse, CheckoutDraft, CheckoutResult, ListingSummary } from '../types';

const API_BASE = '/api/v1';

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error((data as { message?: string; error?: string }).message || (data as { error?: string }).error || 'Request failed');
  }
  return data as T;
}

export async function fetchListings(): Promise<ListingSummary[]> {
  const payload = await requestJson<{ success: boolean; data?: ListingSummary[] }>('/api/v1/listings/');
  return (
    payload.data ?? [
      {
        id: 'demo-1',
        title: 'Modern Dar es Salaam apartment',
        price: 'TZS 180,000',
        rating: 4.9,
        region: 'Dar es Salaam',
        type: 'Luxury',
      },
      {
        id: 'demo-2',
        title: 'Ubungo eco-friendly home',
        price: 'TZS 280,000',
        rating: 4.8,
        region: 'Dar es Salaam',
        type: 'Family',
      },
      {
        id: 'demo-3',
        title: 'Arusha city studio',
        price: 'TZS 120,000',
        rating: 4.7,
        region: 'Arusha',
        type: 'Budget',
      },
    ]
  );
}

export async function submitCheckoutDraft(draft: CheckoutDraft): Promise<CheckoutResult> {
  return requestJson<CheckoutResult>('/api/v1/payments/initiate/', {
    method: 'POST',
    body: JSON.stringify(draft),
  });
}

export async function submitAIChat(payload: AIChatPayload): Promise<AIChatResponse> {
  const formData = new URLSearchParams();
  formData.append('message', payload.message);
  if (payload.sessionId) {
    formData.append('session_id', payload.sessionId);
  }
  formData.append('type', payload.type ?? 'general');

  const response = await fetch(`${API_BASE}/ai/chat/`, {
    method: 'POST',
    headers: {
      'X-Requested-With': 'XMLHttpRequest',
    },
    body: formData,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error((data as { message?: string; error?: string }).message || (data as { error?: string }).error || 'Chat request failed');
  }
  return data as AIChatResponse;
}
