import { MdOutlineDashboard, MdOutlineAgriculture, MdHistory, MdCenterFocusStrong } from 'react-icons/md';

// The only destinations that exist. Sidebar (desktop) and bottom bar (mobile) both read this list.
export const navItems = [
  { key: 'dashboard', label: 'Dashboard', icon: MdOutlineDashboard, path: '/dashboard' },
  { key: 'scan', label: 'Scan', icon: MdCenterFocusStrong, path: '/scan' },
  { key: 'history', label: 'History', icon: MdHistory, path: '/scan/history' },
  { key: 'farm', label: 'Farms', icon: MdOutlineAgriculture, path: '/farm' },
];

// An exact match wins, so '/scan/history' highlights History and not Scan; nested routes ('/farm/3') match their parent.
export function activeKey(pathname) {
  const exact = navItems.find((item) => pathname === item.path);
  if (exact) return exact.key;
  const nested = navItems.find((item) => pathname.startsWith(`${item.path}/`));
  return nested ? nested.key : null;
}
