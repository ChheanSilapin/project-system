
import { useQuery } from '@tanstack/react-query';
import { FolderKanban, UserIcon, UsersIcon} from 'lucide-react';
import { dashboardApi } from '../../api/dashboardApi';

const formatNumber = (n) => (typeof n === 'number' ? n.toLocaleString() : '0');

const MetricsCards = () => {
  const { data, isLoading, isError, error } = useQuery({
    queryKey: ['dashboard', 'summary'],
    queryFn: dashboardApi.getReportsSummary,
    staleTime: 5 * 60 * 1000,
    refetchOnWindowFocus: true,
  });

  if (isLoading) {
    return <MetricsLoadingSkeleton />;
  }

  if (isError) {
    return <MetricsError error={error} />;
  }
  console.log("Data ", data);
  const cards = [
    {
      id: 'clients',
      title: 'Total Clients',
      icon: <UsersIcon className="w-6 h-6" />,
      description: 'Registered clients',
      value: formatNumber(data?.total_clients),
    },
    {
      id: 'developers',
      title: 'Total Developers',
      icon: <UserIcon className="w-6 h-6" />,
      description: 'Registered developers',
      value: formatNumber(data?.total_developers),
    },
    {
      id: 'projects',
      title: 'Total Projects',
      icon: <FolderKanban className="w-6 h-6" />,
      description: 'All projects',
      value: formatNumber(data?.total_projects),
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4 md:gap-6">
      {cards.map((metric) => (
        <MetricCard key={metric.id} {...metric} />
      ))}
    </div>
  );
};

const MetricCard = ({ title, value, icon, description }) => (
  <div className="rounded-2xl border border-green-200 bg-white p-5 shadow-theme-sm dark:border-blue-400 dark:bg-white/[0.03] md:p-6">
    <div className="flex items-center justify-center w-12 h-12 bg-gray-100 rounded-xl dark:bg-gray-800 border border-green-200 dark:border-blue-400">
      <div className="text-green-400 dark:text-blue-400">{icon}</div>
    </div>

    <div className="mt-5">
      <div className="mb-3">
        <span className="text-sm text-gray-500 dark:text-white">{title}</span>
        <h4 className="mt-1 font-bold text-gray-800 text-title-sm dark:text-white/90">{value}</h4>
        {description && (
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">{description}</p>
        )}
      </div>
    </div>
  </div>
);

const MetricsLoadingSkeleton = () => (
  <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4 md:gap-6">
    {[...Array(3)].map((_, index) => (
      <div key={index} className="rounded-2xl border border-green-200 bg-white p-5 shadow-theme-sm dark:border-blue-400 dark:bg-white/[0.03] md:p-6 animate-pulse">
        <div className="w-12 h-12 bg-gray-200 dark:bg-gray-700 rounded-xl mb-5"></div>
        <div className="space-y-3">
          <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-3/4"></div>
          <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/2"></div>
          <div className="h-3 bg-gray-200 dark:bg-gray-700 rounded w-full"></div>
        </div>
      </div>
    ))}
  </div>
);



export default MetricsCards;
