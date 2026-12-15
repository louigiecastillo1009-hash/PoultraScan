import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { MdCenterFocusStrong } from 'react-icons/md';

import { useActiveFarm } from '../context/activeFarmContext';
import { QuickScanModal } from './index';
import { activeKey, navItems } from '../constant/navList';

// Phone/tablet navigation. The Scan tab is the primary action: it opens the quick camera sheet.
export default function BottomNav() {
  const { pathname } = useLocation();
  const { activeFarmId } = useActiveFarm();
  const [quickScanOpen, setQuickScanOpen] = useState(false);
  const active = activeKey(pathname);

  return (
    <>
      <nav
        aria-label="Primary"
        className="fixed inset-x-0 bottom-0 z-40 border-t border-line bg-paper pb-[env(safe-area-inset-bottom)] lg:hidden"
      >
        <ul className="mx-auto flex h-14 w-full max-w-xl items-stretch px-2">
          {navItems.map(({ key, label, icon: Icon, path }) => {
            const isActive = active === key;
            const content = (
              <>
                <Icon className="text-[22px]" aria-hidden="true" />
                <span className="text-[11px] leading-none">{label}</span>
              </>
            );
            const cls = `flex h-full w-full flex-col items-center justify-center gap-1 rounded-lg transition-colors ${
              isActive ? 'font-semibold text-sage-dark' : 'font-medium text-muted active:bg-cream-deep'
            }`;

            return (
              <li key={key} className="flex-1 py-1">
                {key === 'scan' ? (
                  <button
                    type="button"
                    onClick={() => setQuickScanOpen(true)}
                    aria-label="Scan"
                    className={cls}
                  >
                    <span
                      className={`flex h-7 w-12 items-center justify-center rounded-full ${
                        isActive ? 'bg-sage-dark text-white' : 'bg-sage-soft text-sage-dark'
                      }`}
                    >
                      <MdCenterFocusStrong className="text-[20px]" aria-hidden="true" />
                    </span>
                    <span className="text-[11px] leading-none">{label}</span>
                  </button>
                ) : (
                  <Link to={path} aria-current={isActive ? 'page' : undefined} className={cls}>
                    {content}
                  </Link>
                )}
              </li>
            );
          })}
        </ul>
      </nav>

      <QuickScanModal
        isOpen={quickScanOpen}
        onClose={() => setQuickScanOpen(false)}
        farmId={activeFarmId}
      />
    </>
  );
}
