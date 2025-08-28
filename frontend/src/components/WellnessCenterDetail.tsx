import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { 
  ArrowLeft, 
  MapPin, 
  Phone, 
  Mail, 
  ExternalLink, 
  Users
} from 'lucide-react';
import { WellnessCenter } from '../types/wellness';

const WellnessCenterDetail = () => {
  const { id } = useParams<{ id: string }>();
  const [center, setCenter] = useState<WellnessCenter | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadData = async () => {
      try {
        const response = await fetch('/data/cleaned_master_unified_wellness_dataset.json');
        if (!response.ok) {
          throw new Error('Failed to load data');
        }
        const data = await response.json();
        const foundCenter = data.wellness_centers.find((c: WellnessCenter) => c.id === id);
        
        if (!foundCenter) {
          throw new Error('Wellness center not found');
        }
        
        setCenter(foundCenter);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'An error occurred');
      } finally {
        setLoading(false);
      }
    };

    if (id) {
      loadData();
    }
  }, [id]);

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (error || !center) {
    return (
      <div className="text-center py-12">
        <div className="text-red-600 text-lg font-semibold mb-2">Error Loading Center</div>
        <p className="text-gray-600 mb-4">{error || 'Unable to load wellness center data'}</p>
        <Link to="/" className="btn-primary">
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back to Dashboard
        </Link>
      </div>
    );
  }

  // Safe array access with defaults
  const services = center.services || [];
  const packages = center.packages || [];
  const treatments = center.treatments || [];
  const images = center.images || [];
  const logos = center.logos || [];
  const phones = center.contact_info?.phone || [];
  const emails = center.contact_info?.email || [];
  const addresses = center.contact_info?.address || [];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center space-x-4">
        <Link to="/" className="btn-secondary">
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back
        </Link>
        <div className="flex-1">
          <h1 className="text-3xl font-bold text-gray-900">{center.name}</h1>
          <div className="flex items-center space-x-4 mt-2">
            <div className="flex items-center text-gray-600">
              <MapPin className="h-4 w-4 mr-1" />
              <span>{center.location || 'Location not specified'}</span>
            </div>
            <span className="px-3 py-1 bg-primary-100 text-primary-800 text-sm font-medium rounded-full">
              {center.type}
            </span>
            <span className="px-3 py-1 bg-gray-100 text-gray-800 text-sm font-medium rounded-full">
              {center.category}
            </span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Contact Information */}
          <div className="card">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Contact Information</h2>
            <div className="space-y-3">
              {phones.length > 0 && (
                <div className="flex items-center">
                  <Phone className="h-5 w-5 text-gray-400 mr-3" />
                  <div>
                    <div className="font-medium text-gray-900">Phone</div>
                    <div className="text-gray-600">
                      {phones.map((phone, index) => (
                        <div key={index}>{phone}</div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
              
              {emails.length > 0 && (
                <div className="flex items-center">
                  <Mail className="h-5 w-5 text-gray-400 mr-3" />
                  <div>
                    <div className="font-medium text-gray-900">Email</div>
                    <div className="text-gray-600">
                      {emails.map((email, index) => (
                        <div key={index}>{email}</div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
              
              {addresses.length > 0 && (
                <div className="flex items-start">
                  <MapPin className="h-5 w-5 text-gray-400 mr-3 mt-0.5" />
                  <div>
                    <div className="font-medium text-gray-900">Address</div>
                    <div className="text-gray-600">
                      {addresses.map((address, index) => (
                        <div key={index}>{address}</div>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Services */}
          {services.length > 0 && (
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Services</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {services.map((service, index) => (
                  <div key={index} className="p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center">
                      <Users className="h-4 w-4 text-primary-600 mr-2" />
                      <span className="text-gray-800">{service}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Packages */}
          {packages.length > 0 && (
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Packages</h2>
              <div className="space-y-4">
                {packages.map((pkg, index) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4">
                    <h3 className="font-semibold text-gray-900 mb-2">{pkg.title}</h3>
                    {pkg.content && (
                      <p className="text-gray-600 text-sm mb-3 line-clamp-3">{pkg.content}</p>
                    )}
                    <a 
                      href={pkg.link} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="inline-flex items-center text-primary-600 hover:text-primary-700 text-sm"
                    >
                      <ExternalLink className="h-4 w-4 mr-1" />
                      View Package
                    </a>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Treatments */}
          {treatments.length > 0 && (
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Treatments</h2>
              <div className="space-y-4">
                {treatments.map((treatment, index) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4">
                    <h3 className="font-semibold text-gray-900 mb-2">{treatment.title}</h3>
                    {treatment.content && (
                      <p className="text-gray-600 text-sm mb-3 line-clamp-3">{treatment.content}</p>
                    )}
                    <a 
                      href={treatment.link} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="inline-flex items-center text-primary-600 hover:text-primary-700 text-sm"
                    >
                      <ExternalLink className="h-4 w-4 mr-1" />
                      View Treatment
                    </a>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Logo */}
          {logos.length > 0 && (
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Logo</h3>
              <img 
                src={logos[0]} 
                alt={`${center.name} logo`}
                className="w-full h-32 object-contain rounded-lg"
                onError={(e) => {
                  e.currentTarget.style.display = 'none';
                }}
              />
            </div>
          )}

          {/* Quick Stats */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Stats</h3>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-600">Services</span>
                <span className="font-semibold">{services.length}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Packages</span>
                <span className="font-semibold">{packages.length}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Treatments</span>
                <span className="font-semibold">{treatments.length}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-600">Images</span>
                <span className="font-semibold">{images.length}</span>
              </div>
            </div>
          </div>

          {/* External Link */}
          {center.url && (
            <div className="card">
              <a 
                href={center.url} 
                target="_blank" 
                rel="noopener noreferrer"
                className="btn-primary w-full flex items-center justify-center"
              >
                <ExternalLink className="h-4 w-4 mr-2" />
                Visit Website
              </a>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default WellnessCenterDetail; 