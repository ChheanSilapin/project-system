import MetricsCards from '../components/Dashboard/MetricsCards';

const Dashboard = () => {
  return (
    <div className="grid grid-cols-12 gap-4 md:gap-6">
      {/* Row 1: Metrics Cards - Full Width */}
      <div className="col-span-12">
        <MetricsCards />
      </div>
    </div>
  );
};

export default Dashboard;
