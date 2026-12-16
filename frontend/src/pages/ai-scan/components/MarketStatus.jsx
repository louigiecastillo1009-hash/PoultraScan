import Badge from '../../../components/app/Badge';

// Market readiness as one compact badge: Market Ready (green, check) / Not Market Ready (amber) / Needs Review (neutral).
// The wording comes from utils/marketReadiness.marketView; the badge never carries an explanation (that lives in Show More).
const STYLE = {
  ready: { tone: 'success', glyph: '✓' },
  not_ready: { tone: 'warning', glyph: null },
  review: { tone: 'neutral', glyph: null },
};

export default function MarketStatus({ market, size = 'sm' }) {
  const style = STYLE[market.key] ?? STYLE.review;
  return (
    <Badge tone={style.tone} size={size} className="whitespace-nowrap">
      {style.glyph && <span aria-hidden="true">{style.glyph}</span>}
      {market.label}
    </Badge>
  );
}
