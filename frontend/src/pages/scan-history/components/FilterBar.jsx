import { useEffect, useRef, useState } from 'react';
import { MdCheck, MdKeyboardArrowDown, MdSearch } from 'react-icons/md';

import { Button } from '../../../components/index';
import { getMyFarms } from '../../farm/api/farmApi';

export default function FilterBar({ filters, onChange }) {
  const [search, setSearch] = useState(filters.search);
  const [farms, setFarms] = useState([]);

  useEffect(() => {
    getMyFarms()
      .then(setFarms)
      .catch(() => setFarms([]));
  }, []);

  useEffect(() => {
    const timeout = setTimeout(() => {
      if (search !== filters.search) onChange({ search });
    }, 400);
    return () => clearTimeout(timeout);
  }, [search, filters.search, onChange]);

  const hasFilters = filters.search || filters.farmId || filters.dateFrom || filters.dateTo;

  return (
    <div className="flex flex-col gap-2 sm:flex-row sm:flex-wrap sm:items-center">
      <div className="relative w-full sm:min-w-[200px] sm:flex-1">
        <MdSearch
          className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-lg text-muted"
          aria-hidden="true"
        />
        <input
          type="search"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search farms"
          aria-label="Search scans by farm name"
          className="input-field pl-10"
        />
      </div>

      <FarmDropdown
        value={filters.farmId}
        farms={farms}
        onSelect={(farmId) => onChange({ farmId })}
      />

      <input
        type="date"
        value={filters.dateTo}
        onChange={(event) => onChange({ dateTo: event.target.value })}
        aria-label="Show scans up to this date"
        className="input-field w-full sm:w-[160px]"
      />

      {hasFilters && (
        <Button
          type="button"
          variant="ghost"
          onClick={() => {
            setSearch('');
            onChange({ search: '', farmId: '', dateFrom: '', dateTo: '' });
          }}
        >
          Clear
        </Button>
      )}
    </div>
  );
}

function FarmDropdown({ value, farms, onSelect }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    if (!open) return undefined;
    const onPointerDown = (event) => {
      if (ref.current && !ref.current.contains(event.target)) setOpen(false);
    };
    const onKeyDown = (event) => {
      if (event.key === 'Escape') setOpen(false);
    };
    document.addEventListener('pointerdown', onPointerDown);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('pointerdown', onPointerDown);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [open]);

  const options = [{ id: '', farm_name: 'All farms' }, ...farms];
  const selected = options.find((option) => String(option.id) === String(value)) || options[0];

  return (
    <div ref={ref} className="relative w-full sm:w-[200px]">
      <button
        type="button"
        onClick={() => setOpen((current) => !current)}
        aria-label="Filter by farm"
        aria-haspopup="listbox"
        aria-expanded={open}
        className="input-field flex w-full cursor-pointer items-center justify-between gap-2 text-left"
      >
        <span className="truncate">{selected.farm_name}</span>
        <MdKeyboardArrowDown
          aria-hidden="true"
          className={`shrink-0 text-lg text-muted transition-transform duration-200 ${
            open ? 'rotate-180' : ''
          }`}
        />
      </button>

      <ul
        role="listbox"
        aria-label="Farms"
        className={`absolute left-0 right-0 top-full z-30 mt-1.5 max-h-64 origin-top overflow-y-auto rounded-xl border border-line bg-paper p-1 shadow-lg transition-all duration-200 ease-out ${
          open
            ? 'visible translate-y-0 scale-100 opacity-100'
            : 'invisible -translate-y-1 scale-95 opacity-0'
        }`}
      >
        {options.map((option) => {
          const active = option === selected;
          return (
            <li key={option.id === '' ? 'all' : option.id} role="option" aria-selected={active}>
              <button
                type="button"
                tabIndex={open ? 0 : -1}
                onClick={() => {
                  onSelect(String(option.id));
                  setOpen(false);
                }}
                className={`flex w-full items-center justify-between gap-2 rounded-lg px-3 py-2 text-left text-sm transition-colors duration-150 ${
                  active
                    ? 'bg-sage-soft font-semibold text-ink'
                    : 'text-soft hover:bg-cream-deep hover:text-ink'
                }`}
              >
                <span className="truncate">{option.farm_name}</span>
                {active && <MdCheck aria-hidden="true" className="shrink-0 text-base text-sage-dark" />}
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}
