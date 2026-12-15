import { useNavigate } from 'react-router-dom';

import { Button } from '../../../components/index';

export default function NotFound() {
  const navigate = useNavigate();

  return (
    <div className="flex min-h-[calc(100dvh-14rem)] items-center justify-center py-4">
      <div className="w-full max-w-sm text-center">
        <p className="text-sm font-semibold tabular-nums text-muted">404</p>
        <h1 className="mt-1 text-xl font-semibold text-ink">Page not found</h1>
        <p className="mt-2 text-[13px] leading-5 text-muted">This page doesn&apos;t exist or has moved.</p>

        <div className="mt-6 flex flex-col justify-center gap-2 sm:flex-row">
          <Button variant="secondary" onClick={() => navigate('/dashboard')}>
            Dashboard
          </Button>
          <Button onClick={() => navigate('/scan')}>Start scan</Button>
        </div>
      </div>
    </div>
  );
}
