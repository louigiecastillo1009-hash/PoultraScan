// Market readiness as one plain status plus, when it helps, one short reason. The status and thresholds come from the backend;
// the wording and tone are chosen once, in utils/scanPresentation.marketView.
const TONE = {
  ready: 'font-medium text-sage-dark',
  likely: 'font-medium text-sage-dark',
  health: 'font-medium text-warn',
  urgent: 'font-medium text-critical',
  not_ready: 'text-ink',
  unable: 'text-muted',
};

export default function MarketStatus({ market, showReason = true }) {
  return (
    <>
      <span className={TONE[market.key] ?? TONE.unable}>{market.label}</span>
      {showReason && market.reason && <span className="block text-xs font-normal text-muted">{market.reason}</span>}
    </>
  );
}
