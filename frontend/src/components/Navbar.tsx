import { Flower2, BarChart3, Home } from 'lucide-react';

const Navbar = () => {
  return (
    <nav className="bg-white shadow-sm border-b border-gray-200">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center space-x-3">
            <Flower2 className="h-8 w-8 text-primary-600" />
            <div>
              <h1 className="text-xl font-bold text-gray-900">Wellness Dashboard</h1>
              <p className="text-sm text-gray-500">Nepal Wellness Data Analytics</p>
            </div>
          </div>
          
          <div className="flex items-center space-x-4">
            <a href="/" className="flex items-center space-x-2 text-gray-600 hover:text-primary-600 transition-colors">
              <Home className="h-5 w-5" />
              <span>Dashboard</span>
            </a>
            <div className="flex items-center space-x-2 text-gray-600">
              <BarChart3 className="h-5 w-5" />
              <span>Analytics</span>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar; 