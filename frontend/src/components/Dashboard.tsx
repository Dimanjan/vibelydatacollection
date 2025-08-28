import { useState, useEffect } from 'react';
import { 
  Building2, 
  Users, 
  Package, 
  Image, 
} from 'lucide-react';
import { WellnessDataset } from '../types/wellness';
import StatCard from './StatCard';
import WellnessCenterCard from './WellnessCenterCard';

const Dashboard = () => {
  const [data, setData] = useState<WellnessDataset | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadData = async () => {
      try {
        const response = await fetch('/data/cleaned_master_unified_wellness_dataset.json');
        if (!response.ok) {
          throw new Error('Failed to load data');
        }
        const wellnessData: WellnessDataset = await response.json();
        setData(wellnessData);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An error occurred');
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="text-center py-12">
        <div className="text-red-600 text-lg font-semibold mb-2">Error Loading Data</div>
        <p className="text-gray-600">{error || 'Unable to load wellness data'}</p>
      </div>
    );
  }

  const { summary, wellness_centers } = data;

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Wellness Data Dashboard</h1>
        <p className="text-gray-600">Comprehensive analytics of wellness centers in Nepal</p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Centers"
          value={summary.total_centers}
          icon={Building2}
          color="blue"
        />
        <StatCard
          title="Total Services"
          value={summary.total_services}
          icon={Users}
          color="green"
        />
        <StatCard
          title="Total Packages"
          value={summary.total_packages}
          icon={Package}
          color="purple"
        />
        <StatCard
          title="Total Images"
          value={summary.total_images}
          icon={Image}
          color="orange"
        />
      </div>

      {/* Data Quality Metrics */}
      <div className="card">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Data Quality Overview</h2>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">{summary.data_quality.centers_with_services}</div>
            <div className="text-sm text-gray-600">With Services</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-blue-600">{summary.data_quality.centers_with_images}</div>
            <div className="text-sm text-gray-600">With Images</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-purple-600">{summary.data_quality.centers_with_logos}</div>
            <div className="text-sm text-gray-600">With Logos</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">{summary.data_quality.centers_with_contact}</div>
            <div className="text-sm text-gray-600">With Contact</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-red-600">{summary.data_quality.centers_with_pricing}</div>
            <div className="text-sm text-gray-600">With Pricing</div>
          </div>
        </div>
      </div>

      {/* Wellness Centers Grid */}
      <div>
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Wellness Centers</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {wellness_centers.map((center) => (
            <WellnessCenterCard key={center.id} center={center} />
          ))}
        </div>
      </div>
    </div>
  );
};

export default Dashboard; 