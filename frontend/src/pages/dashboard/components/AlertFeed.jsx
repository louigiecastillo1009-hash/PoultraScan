import Surface from '../../../components/app/Surface';
import SectionHeading from '../../../components/app/SectionHeading';

function timeAgo(value) {
  if (!value) return '';
  const diffMs = Date.now() - new Date(value).getTime();
  const mins = Math.floor(diffMs / 60000);
  if (mins < 1) return 'Just now';
  if (mins < 60) return `${mins} min ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs} hr ago`;
  const days = Math.floor(hrs / 24);
  return `${days} day${days === 1 ? '' : 's'} ago`;
}

export default function AlertFeed({ recentEvents = [] }) {
  return (
    <Surface padding="none" className="flex flex-col overflow-hidden">
      <div className="px-4 pb-1 pt-4 sm:px-5">
        <SectionHeading title="Alerts" />
      </div>

      {recentEvents.length === 0 ? (
        <p className="px-4 pb-4 pt-2 text-[13px] text-muted sm:px-5">No alerts.</p>
      ) : (
        <ul className="max-h-[300px] divide-y divide-line overflow-y-auto">
          {recentEvents.map((alert, index) => {
            const flagged = alert.type === 'anomaly';
            return (
              <li key={`${alert.created_at || 'event'}-${index}`} className="px-4 py-2.5 sm:px-5">
                <p className="text-[13px] leading-snug text-ink">
                  <span className={`font-semibold ${flagged ? 'text-critical' : 'text-sage-dark'}`}>
                    {flagged ? 'Flagged · ' : 'Done · '}
                  </span>
                  {alert.title}
                </p>
                <p className="mt-0.5 text-xs text-muted">
                  {alert.farm_name} · {timeAgo(alert.created_at)}
                </p>
              </li>
            );
          })}
        </ul>
      )}
    </Surface>
  );
}
