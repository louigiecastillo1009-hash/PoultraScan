import Badge from '../../../components/app/Badge';

// Health is always text + glyph + tone, never colour alone. Healthy green, Not Healthy red, Retake Photo neutral.
const STYLE = {
  clear: { tone: 'success', glyph: '✓' },
  concern: { tone: 'danger', glyph: '!' },
  unclear: { tone: 'neutral', glyph: '↻' },
};

export default function HealthBadge({ health, size = 'md' }) {
  const style = STYLE[health.key] ?? STYLE.unclear;
  return (
    <Badge tone={style.tone} size={size}>
      <span aria-hidden="true">{style.glyph}</span>
      {health.label}
    </Badge>
  );
}
