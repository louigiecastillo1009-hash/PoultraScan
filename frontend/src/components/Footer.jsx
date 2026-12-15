import { useState } from 'react';

import {
  FeedbackModal,
  ContactSupportContent,
  InfoModal,
  PrivacyPolicyContent,
  TermsOfServiceContent,
} from './index';

// One quiet line. The estimate disclaimer stays visible on every page.
export default function Footer() {
  const [feedbackOpen, setFeedbackOpen] = useState(false);
  const [activeInfo, setActiveInfo] = useState(null); // null | 'privacy' | 'terms' | 'support'

  const links = [
    { label: 'Privacy', action: () => setActiveInfo('privacy') },
    { label: 'Terms', action: () => setActiveInfo('terms') },
    { label: 'Support', action: () => setActiveInfo('support') },
    { label: 'Feedback', action: () => setFeedbackOpen(true) },
  ];

  return (
    <>
      <footer className="mb-[calc(env(safe-area-inset-bottom)+3.5rem)] border-t border-line lg:mb-0">
        <div className="flex w-full flex-col gap-2 px-4 py-4 text-xs text-muted sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">
          <p>
            © {new Date().getFullYear()} Poultry Scan · AI-assisted estimates, not a veterinary diagnosis.
          </p>
          <ul className="flex flex-wrap items-center gap-x-4 gap-y-1">
            {links.map((link) => (
              <li key={link.label}>
                <button
                  type="button"
                  onClick={link.action}
                  className="rounded font-medium text-soft transition-colors hover:text-ink"
                >
                  {link.label}
                </button>
              </li>
            ))}
          </ul>
        </div>
      </footer>

      <FeedbackModal isOpen={feedbackOpen} onClose={() => setFeedbackOpen(false)} />

      <InfoModal isOpen={activeInfo === 'privacy'} onClose={() => setActiveInfo(null)} title="Privacy Policy">
        <PrivacyPolicyContent />
      </InfoModal>

      <InfoModal isOpen={activeInfo === 'terms'} onClose={() => setActiveInfo(null)} title="Terms of Service">
        <TermsOfServiceContent />
      </InfoModal>

      <InfoModal isOpen={activeInfo === 'support'} onClose={() => setActiveInfo(null)} title="Contact Support">
        <ContactSupportContent />
      </InfoModal>
    </>
  );
}
