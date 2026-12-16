// The ONE place market readiness is turned into words. The backend decides the status and the 1.5 kg threshold (utils/market_readiness.py)
// and keeps the measured-vs-estimated provenance in the saved record; this only chooses what a farmer reads, in three plain labels.
// Every screen (scan result, single result, summary counts, history detail) goes through marketView, so the mapping cannot drift.

export const MARKET_LABEL = Object.freeze({
  ready: 'Market Ready',
  not_ready: 'Not Market Ready',
  review: 'Needs Review',
});

// Backend status code -> farmer-facing group. A health problem (flagged or still to be checked) is "Not Market Ready";
// anything the photo could not settle (no weight, unclear health, retake) is "Needs Review". Nothing unsettled is ever "Market Ready".
const GROUP_BY_STATUS = {
  MARKET_READY_PRELIMINARY: 'ready',
  MARKET_LIKELY_READY: 'ready',
  NOT_MARKET_READY: 'not_ready',
  PENDING_HEALTH_REVIEW: 'not_ready',
  URGENT_EXAMINATION_REQUIRED: 'not_ready',
  PENDING_ASSESSMENT: 'review',
  RESCAN_REQUIRED: 'review',
  NEEDS_CHECKING: 'review',
};

// Labels saved before status codes existed (or already rewritten by plainLanguage.marketLabel). Lower-cased, "(estimate)" removed.
const READY_LABELS = new Set(['market ready', 'ready for market', 'ready', 'likely ready']);
const NOT_READY_LABELS = new Set(['not market ready', 'not ready', 'not yet ready', 'health check needed', 'needs a vet check now']);

const ESTIMATED_WEIGHT_METHODS = ['legacy_visual'];

const num = (v) => (v == null || v === '' || typeof v === 'boolean' || !Number.isFinite(Number(v)) ? null : Number(v));

function groupOf(chicken) {
  const status = chicken?.market_status;
  if (status && GROUP_BY_STATUS[status]) return GROUP_BY_STATUS[status];
  const stored = String(chicken?.market_ready_label ?? '').toLowerCase().replace(/\s*\(estimate\)\s*$/, '').trim();
  if (READY_LABELS.has(stored)) return 'ready';
  if (NOT_READY_LABELS.has(stored)) return 'not_ready';
  if (!stored && chicken?.market_ready === true) return 'ready';
  return 'review';
}

// One short, practical line for "Show More" only (never in the table). null when there is nothing useful to add.
function hintFor(chicken, key) {
  if (key === 'ready') return null;
  const status = chicken?.market_status;
  const weight = num(chicken?.display_weight);
  const target = num(chicken?.market_target_kg);
  if (key === 'not_ready') {
    // (status is the backend code; a pending health review or an urgent flag outranks the weight)
    if (status === 'URGENT_EXAMINATION_REQUIRED') return 'See a veterinarian before any selling decision.';
    if (status === 'PENDING_HEALTH_REVIEW') return 'Health check recommended.';
    if (weight != null && target != null && weight < target) return `Below the ${target} kg market weight.`;
    return null;
  }
  return weight == null ? 'Weight estimate unavailable.' : 'Take a clearer photo.';
}

// { key: 'ready' | 'not_ready' | 'review', label, estimated, hint }
//   estimated: the weight behind this result is an AI estimate (kept for the disclaimer; the backend record keeps the full provenance).
export function marketView(chicken) {
  const key = groupOf(chicken);
  const estimated = chicken?.market_status === 'MARKET_LIKELY_READY' || ESTIMATED_WEIGHT_METHODS.includes(chicken?.weight_method);
  return { key, label: MARKET_LABEL[key], estimated, hint: hintFor(chicken, key) };
}

// Counts that always agree with the rows: estimated-ready chickens are counted as ready.
export function marketCounts(chickens) {
  const counts = { ready: 0, not_ready: 0, review: 0, total: 0 };
  for (const chicken of chickens ?? []) {
    counts[marketView(chicken).key] += 1;
    counts.total += 1;
  }
  return counts;
}

// The label plain-language wording shares with every screen (used where only text is needed).
export const marketLabel = (chicken) => marketView(chicken).label;
