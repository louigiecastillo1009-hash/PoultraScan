import { useState, useEffect, useCallback, useRef } from 'react';
import { getScanHistory, deleteScanSummary } from '../api/scanHistoryApi';

const PAGE_SIZE = 10;

export function useScanHistory() {
  const [scans, setScans] = useState([]);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [hasMore, setHasMore] = useState(true);

  const [filters, setFilters] = useState({ search: '', farmId: '', dateFrom: '', dateTo: '' });

  // Only the newest request may update the list (fast typing/paging must not show an older answer).
  const requestId = useRef(0);

  const fetchPage = useCallback(async (pageNum, currentFilters) => {
    const mine = ++requestId.current;
    setLoading(true);
    setError(null);
    try {
      const skip = (pageNum - 1) * PAGE_SIZE;
      const data = await getScanHistory({ skip, limit: PAGE_SIZE, ...currentFilters });
      if (mine !== requestId.current) return;
      setScans(data);
      setHasMore(data.length === PAGE_SIZE);
    } catch (err) {
      if (mine !== requestId.current) return;
      setError(err.message || 'Couldn’t load history.');
    } finally {
      if (mine === requestId.current) setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchPage(page, filters);
    return () => { requestId.current += 1; }; // unmount: ignore the answer
  }, [page, filters, fetchPage]);

  const updateFilters = useCallback((newFilters) => {
    setPage(1);
    setFilters((prev) => ({ ...prev, ...newFilters }));
  }, []);

  const nextPage = () => {
    if (hasMore) setPage((p) => p + 1);
  };

  const prevPage = () => {
    setPage((p) => Math.max(1, p - 1));
  };

  const removeScan = async (summaryId) => {
    const prevScans = scans;
    setScans((s) => s.filter((item) => item.summary_id !== summaryId));
    try {
      await deleteScanSummary(summaryId);
    } catch (err) {
      setScans(prevScans);
      setError(err.message || 'Couldn’t delete scan.');
    }
  };

  return {
    scans,
    page,
    hasMore,
    loading,
    error,
    filters,
    updateFilters,
    nextPage,
    prevPage,
    removeScan,
    refetch: () => fetchPage(page, filters),
  };
}