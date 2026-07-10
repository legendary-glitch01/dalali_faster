import { useState } from 'react';
import { submitAIChat } from '../lib/api';
import type { AIMessage } from '../types';

export default function ChatPanel() {
  const [messages, setMessages] = useState<AIMessage[]>([
    {
      role: 'assistant',
      content: 'Hello! I can help with property questions, pricing guidance, and the next steps for a Tanzanian deal.',
    },
  ]);
  const [draft, setDraft] = useState('');
  const [sessionId, setSessionId] = useState<string | undefined>();
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = draft.trim();
    if (!trimmed) {
      return;
    }

    setMessages((current) => [...current, { role: 'user', content: trimmed }]);
    setDraft('');
    setLoading(true);

    try {
      const response = await submitAIChat({ message: trimmed, sessionId, type: 'general' });
      setSessionId(response.session_id || sessionId);
      setMessages((current) => [
        ...current,
        { role: 'assistant', content: response.response || response.message || 'No response yet.' },
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        { role: 'assistant', content: error instanceof Error ? error.message : 'The assistant is unavailable right now.' },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="panel" aria-label="Live AI chat">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Live chat</p>
          <h2>Ask the assistant</h2>
        </div>
        <span className="status-pill">{loading ? 'Thinking…' : 'Online'}</span>
      </div>
      <div className="chat-thread">
        {messages.map((message, index) => (
          <div key={`${message.role}-${index}`} className={`chat-bubble ${message.role}`}>
            {message.content}
          </div>
        ))}
      </div>
      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Ask about pricing, paperwork, or a listing"
        />
        <button className="button button-primary" type="submit" disabled={loading}>
          {loading ? 'Sending…' : 'Send'}
        </button>
      </form>
    </section>
  );
}
