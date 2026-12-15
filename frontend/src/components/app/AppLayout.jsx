import { useEffect, useState } from 'react';
import { Outlet, useLocation } from 'react-router-dom';

import TopNav from '../TopNav';
import Sidebar from '../Sidebar';
import BottomNav from '../BottomNav';
import Footer from '../Footer';

const STORAGE_KEY = 'poultryscan.sidebarCollapsed';

function readCollapsed() {
  try {
    return localStorage.getItem(STORAGE_KEY) === '1';
  } catch {
    return false;
  }
}

export default function AppLayout() {
  const { pathname } = useLocation();
  const [collapsed, setCollapsed] = useState(readCollapsed);

  const toggleSidebar = () => {
    setCollapsed((current) => {
      const next = !current;
      try {
        localStorage.setItem(STORAGE_KEY, next ? '1' : '0');
      } catch {
        // Preference just won't persist.
      }
      return next;
    });
  };

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' });
  }, [pathname]);

  return (
    <div
      className={`min-h-dvh bg-canvas text-ink antialiased transition-[padding] duration-200 motion-reduce:transition-none ${
        collapsed ? 'lg:pl-16' : 'lg:pl-56'
      }`}
    >
      <Sidebar collapsed={collapsed} onToggle={toggleSidebar} />

      <div className="flex min-h-dvh flex-col">
        <TopNav />

        <main className="w-full flex-1">
          <div className="mx-auto w-full max-w-[1200px] px-4 pb-24 pt-5 sm:px-6 lg:px-8 lg:pb-10 lg:pt-6">
            <div key={pathname} className="animate-fade-in-up">
              <Outlet />
            </div>
          </div>
        </main>

        <Footer />
      </div>

      <BottomNav />
    </div>
  );
}
