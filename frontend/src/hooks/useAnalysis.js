import { useQuery } from '@tanstack/react-query';
import { getAnalysis } from '../utils/api';

export function useAnalysis(id) {
  return useQuery({
    queryKey: ['analysis', id],
    queryFn: () => getAnalysis(id),
    enabled: !!id,
    refetchInterval: (query) => {
      const data = query.state.data;
      if (
        data &&
        data.status !== 'completed' &&
        data.status !== 'failed' &&
        data.status !== 'error' &&
        data.risk_score === undefined
      ) {
        return 3000;
      }
      return false;
    },
    refetchOnWindowFocus: false,
    staleTime: 1000 * 60 * 10,
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 10000),
  });
}

export default useAnalysis;
