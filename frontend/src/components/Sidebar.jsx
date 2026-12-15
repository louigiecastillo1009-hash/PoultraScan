import { Link, useLocation } from 'react-router-dom';
import { MdBiotech, MdKeyboardDoubleArrowLeft, MdKeyboardDoubleArrowRight } from 'react-icons/md';

import { activeKey, navItems } from '../constant/navList';

export function BrandMark({ className = '', compact = false }) {
  return (
    <Link
      to="/dashboard"
      aria-label="Poultry Scan dashboard"
      className={`flex min-w-0 items-center gap-2.5 rounded-lg ${className}`}
    >
      <span className="relative flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-ink text-cream">
        <MdBiotech className="text-[17px]" aria-hidden="true" />
        <span
          className="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full border-2 border-canvas bg-gold"
          aria-hidden="true"
        />
      </span>
      <span
        className={`truncate font-display text-[1.1rem] font-semibold leading-none tracking-[-0.02em] text-ink ${
          compact ? 'sr-only' : ''
        }`}
      >
        Poultry Scan
      </span>
    </Link>
  );
}

// Desktop navigation (lg and up). Phones and tablets use the bottom bar.
// Collapsed, it shrinks to an icon rail; the labels stay available to screen readers and as hover titles.
export default function Sidebar({ collapsed = false, onToggle }) {
  const { pathname } = useLocation();
  const active = activeKey(pathname);
  const ToggleIcon = collapsed ? MdKeyboardDoubleArrowRight : MdKeyboardDoubleArrowLeft;

  return (
    <aside
      className={`fixed inset-y-0 left-0 z-40 hidden flex-col border-r border-line bg-paper transition-[width] duration-200 motion-reduce:transition-none lg:flex ${
        collapsed ? 'w-16' : 'w-56'
      }`}
    >
      <div className={`flex h-14 shrink-0 items-center ${collapsed ? 'justify-center' : 'px-4'}`}>
        <BrandMark compact={collapsed} />
      </div>

      <nav aria-label="Primary" className="flex-1 px-3 py-2">
        <ul className="flex flex-col gap-0.5">
          {navItems.map(({ key, label, icon: Icon, path }) => {
            const isActive = active === key;
            return (
              <li key={key}>
                <Link
                  to={path}
                  title={collapsed ? label : undefined}
                  aria-current={isActive ? 'page' : undefined}
                  className={`flex h-9 items-center rounded-lg text-[13px] font-medium transition-colors ${
                    collapsed ? 'justify-center' : 'gap-2.5 px-2.5'
                  } ${isActive ? 'bg-sage-soft text-sage-dark' : 'text-soft hover:bg-cream-deep hover:text-ink'}`}
                >
                  <Icon className="shrink-0 text-[18px]" aria-hidden="true" />
                  <span className={collapsed ? 'sr-only' : 'truncate'}>{label}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      <div className="border-t border-line px-3 py-2">
        <button
          type="button"
          onClick={onToggle}
          aria-expanded={!collapsed}
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          title={collapsed ? 'Expand sidebar' : undefined}
          className={`flex h-9 w-full items-center rounded-lg text-[13px] font-medium text-soft transition-colors hover:bg-cream-deep hover:text-ink ${
            collapsed ? 'justify-center' : 'gap-2.5 px-2.5'
          }`}
        >
          <ToggleIcon className="shrink-0 text-[18px]" aria-hidden="true" />
          {!collapsed && <span>Collapse</span>}
        </button>
      </div>
    </aside>
  );
}
