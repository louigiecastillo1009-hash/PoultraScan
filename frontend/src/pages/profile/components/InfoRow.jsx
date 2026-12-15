// One label/value line of the account details list. Optional action sits on the right.
export default function InfoRow({ label, value, action = null }) {
  return (
    <div className="flex min-h-12 items-center justify-between gap-3 py-2">
      <div className="min-w-0">
        <dt className="text-xs text-muted">{label}</dt>
        <dd className="mt-0.5 truncate text-[13px] font-medium text-ink">{value || 'Not provided'}</dd>
      </div>
      {action}
    </div>
  );
}
