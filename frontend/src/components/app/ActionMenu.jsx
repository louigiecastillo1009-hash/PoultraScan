import { useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { MdMoreVert } from 'react-icons/md';

const MENU_WIDTH = 160;
const ROW_HEIGHT = 36;

// Compact "…" row menu. items: [{ label, onSelect, danger?, disabled?, icon? }]
// The list is drawn in a portal with fixed position so a table or card with overflow:hidden can never clip it,
// and it opens upward when there is no room below.
export default function ActionMenu({ items, label = 'Row actions' }) {
  const [place, setPlace] = useState(null); // null = closed; otherwise { top|bottom, right }
  const buttonRef = useRef(null);
  const menuRef = useRef(null);
  const open = place !== null;

  const toggle = () => {
    if (open) {
      setPlace(null);
      return;
    }
    const rect = buttonRef.current.getBoundingClientRect();
    const needed = items.length * ROW_HEIGHT + 16;
    const room = window.innerHeight - rect.bottom;
    const right = Math.max(8, window.innerWidth - rect.right);
    setPlace(room < needed && rect.top > needed ? { bottom: window.innerHeight - rect.top + 4, right } : { top: rect.bottom + 4, right });
  };

  useEffect(() => {
    if (!open) return undefined;
    const close = () => setPlace(null);
    const onPointer = (event) => {
      if (buttonRef.current?.contains(event.target) || menuRef.current?.contains(event.target)) return;
      close();
    };
    const onKey = (event) => {
      if (event.key === 'Escape') {
        close();
        buttonRef.current?.focus();
      }
    };
    document.addEventListener('pointerdown', onPointer);
    document.addEventListener('keydown', onKey);
    window.addEventListener('resize', close);
    window.addEventListener('scroll', close, true);
    return () => {
      document.removeEventListener('pointerdown', onPointer);
      document.removeEventListener('keydown', onKey);
      window.removeEventListener('resize', close);
      window.removeEventListener('scroll', close, true);
    };
  }, [open]);

  return (
    <div className="relative inline-block text-left">
      <button
        ref={buttonRef}
        type="button"
        onClick={toggle}
        aria-haspopup="menu"
        aria-expanded={open}
        aria-label={label}
        className="flex h-9 w-9 items-center justify-center rounded-lg text-muted transition-colors hover:bg-cream-deep hover:text-ink sm:h-8 sm:w-8"
      >
        <MdMoreVert className="text-lg" aria-hidden="true" />
      </button>
      {open &&
        createPortal(
          <div
            ref={menuRef}
            role="menu"
            style={{ position: 'fixed', width: MENU_WIDTH, ...place }}
            className="z-[80] overflow-hidden rounded-lg border border-line bg-white py-1 shadow-pop animate-menu-pop"
          >
            {items.map(({ label: itemLabel, onSelect, danger, disabled, icon: Icon }) => (
              <button
                key={itemLabel}
                type="button"
                role="menuitem"
                disabled={disabled}
                onClick={() => {
                  setPlace(null);
                  onSelect();
                }}
                className={`flex w-full items-center gap-2 px-3 py-2 text-left text-[13px] transition-colors disabled:opacity-40 ${
                  danger ? 'text-critical hover:bg-critical-soft' : 'text-ink hover:bg-cream-deep'
                }`}
              >
                {Icon && <Icon className="text-base" aria-hidden="true" />}
                {itemLabel}
              </button>
            ))}
          </div>,
          document.body
        )}
    </div>
  );
}
