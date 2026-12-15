import { useState } from 'react';
import { MdCheckCircle } from 'react-icons/md';

import { Button, ModalShell, Notice, TextField } from './app/index';
import { FeedbackAPI } from '../api/feedbackApi';

const FORM_ID = 'feedback-form';

export default function FeedbackModal({ isOpen, onClose }) {
  const [message, setMessage] = useState('');
  const [senderEmail, setSenderEmail] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isSent, setIsSent] = useState(false);

  if (!isOpen) return null;

  const handleClose = () => {
    setMessage('');
    setSenderEmail('');
    setError(null);
    setIsSent(false);
    onClose();
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!message.trim()) return;

    setLoading(true);
    setError(null);
    try {
      await FeedbackAPI.send({
        senderEmail,
        message,
      });
      setIsSent(true);
    } catch {
      setError('Couldn’t send feedback. Try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <ModalShell
      open
      onClose={handleClose}
      title={isSent ? 'Feedback sent' : 'Send feedback'}
      description={
        isSent
          ? 'Thanks for your feedback.'
          : 'Report a bug or share a suggestion.'
      }
      size="sm"
      footer={
        isSent ? (
          <Button type="button" className="w-full" onClick={handleClose}>
            Close
          </Button>
        ) : (
          <Button type="submit" form={FORM_ID} className="w-full" loading={loading}>
            Send
          </Button>
        )
      }
    >
      {isSent ? (
        <p className="flex items-center gap-2 text-[13px] text-soft">
          <MdCheckCircle className="text-lg text-sage-dark" aria-hidden="true" />
          We read every message.
        </p>
      ) : (
        <form id={FORM_ID} onSubmit={handleSubmit} className="flex flex-col gap-4">
          {error && (
            <Notice tone="error" title="Couldn't send feedback.">
              {error}
            </Notice>
          )}

          <TextField
            label="Your email (optional)"
            type="email"
            value={senderEmail}
            onChange={(event) => setSenderEmail(event.target.value)}
            placeholder="you@example.com"
            autoComplete="email"
          />

          <div>
            <label
              htmlFor="feedback-message"
              className="mb-1.5 block text-[13px] font-medium text-ink"
            >
              Message
            </label>
            <textarea
              id="feedback-message"
              required
              rows={5}
              value={message}
              onChange={(event) => setMessage(event.target.value)}
              placeholder="Your message"
              className="input-field resize-none"
            />
          </div>
        </form>
      )}
    </ModalShell>
  );
}
