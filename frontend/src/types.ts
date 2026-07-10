export interface ListingSummary {
  id: string;
  title: string;
  price: string;
  rating: number;
  region: string;
  type: string;
}

export interface AIMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface CheckoutDraft {
  amount: number;
  buyerName: string;
  email: string;
  note: string;
}

export interface CheckoutResult {
  success: boolean;
  message?: string;
  error?: string;
}

export interface AIChatPayload {
  message: string;
  sessionId?: string;
  type?: string;
}

export interface AIChatResponse {
  response?: string;
  message?: string;
  session_id?: string;
  error?: string;
}
