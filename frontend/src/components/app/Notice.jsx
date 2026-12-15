import { FiAlertCircle, FiCheckCircle, FiInfo, FiX } from 'react-icons/fi';
import { MdErrorOutline } from 'react-icons/md';

const tones = {
  error: { wrap: 'border-[#E9C4BE] bg-critical-soft text-critical', icon: MdErrorOutline },
  success: { wrap: 'border-[#CFDDB8] bg-success-soft text-sage-dark', icon: FiCheckCircle },
  warning: { wrap: 'border-[#E8D7B4] bg-warn-soft text-warn', icon: FiAlertCircle },
  info: { wrap: 'border-line bg-cream-deep/70 text-soft', icon: FiInfo },
};

export default function Notice({ tone = 'info', title, children, action, onClose, className = '' }) {
  const config = tones[tone] || tones.info;
  const Icon = config.icon;

  return (
    <div
      role={tone === 'error' ? 'alert' : 'status'}
      className={`flex items-start gap-2.5 rounded-lg border px-3 py-2.5 ${config.wrap} ${className}`}
    >
      <Icon className="mt-0.5 shrink-0 text-base" aria-hidden="true" />
      <div className="min-w-0 flex-1">
        {title && <p className="text-[13px] font-semibold leading-5">{title}</p>}
        {children && <div className="text-xs leading-5">{children}</div>}
        {action && <div className="mt-2">{action}</div>}
      </div>
      {onClose && (
        <button
          type="button"
          onClick={onClose}
          aria-label="Dismiss"
          className="rounded-md p-1 opacity-70 transition-opacity hover:opacity-100"
        >
          <FiX className="text-sm" />
        </button>
      )}
    </div>
  );
}
