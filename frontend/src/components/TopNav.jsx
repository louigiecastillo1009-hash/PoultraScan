import { NotificationsMenu, ProfileMenu } from './index';
import { BrandMark } from './Sidebar';

// Slim top bar: brand on phones/tablets (the sidebar carries it on desktop), notifications and account always.
function TopNav() {
  return (
    <header className="sticky top-0 z-30 border-b border-line bg-canvas pt-[env(safe-area-inset-top)]">
      <div className="flex h-14 w-full items-center justify-between gap-3 px-4 sm:px-6 lg:justify-end lg:px-8">
        <BrandMark className="lg:hidden" />
        <div className="flex items-center gap-1.5">
          <NotificationsMenu />
          <ProfileMenu />
        </div>
      </div>
    </header>
  );
}

export default TopNav;
