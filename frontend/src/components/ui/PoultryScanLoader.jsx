/**
 * Loading indicator. One restrained spinner used everywhere (kept under its original name so existing
 * callers keep working). `size` is in px; pass `label={null}` for the icon only.
 */
export default function PoultryScanLoader({
  size = 32,
  label = 'Loading…',
  labelClassName = 'text-muted',
  className = '',
}) {
  const px = Math.min(size, 40);
  return (
    <div className={`flex flex-col items-center justify-center gap-2.5 ${className}`} role="status" aria-live="polite">
      <span
        style={{ width: px, height: px }}
        className="block animate-spin rounded-full border-2 border-line-strong border-t-sage-dark"
        aria-hidden="true"
      />
      {label && <p className={`text-[13px] font-medium ${labelClassName}`}>{label}</p>}
      <span className="sr-only">Loading</span>
    </div>
  );
}
