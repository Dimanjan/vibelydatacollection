import { Link } from 'react-router-dom';
import { MapPin, Phone, Mail, ExternalLink, Users, Package, Image } from 'lucide-react';
import { WellnessCenter } from '../types/wellness';

interface WellnessCenterCardProps {
  center: WellnessCenter;
}

const WellnessCenterCard = ({ center }: WellnessCenterCardProps) => {
  const hasLogo = center.logos && center.logos.length > 0;
  const logoUrl = hasLogo ? center.logos[0] : null;

  // Safe array access with defaults
  const services = center.services || [];
  const packages = center.packages || [];
  const images = center.images || [];
  const phones = center.contact_info?.phone || [];
  const emails = center.contact_info?.email || [];

  return (
    <div className="card hover:shadow-lg transition-shadow">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900 mb-1">{center.name}</h3>
          <div className="flex items-center text-sm text-gray-600 mb-2">
            <MapPin className="h-4 w-4 mr-1" />
            <span>{center.location || 'Location not specified'}</span>
          </div>
          <div className="flex items-center space-x-2">
            <span className="px-2 py-1 bg-primary-100 text-primary-800 text-xs font-medium rounded">
              {center.type}
            </span>
            <span className="px-2 py-1 bg-gray-100 text-gray-800 text-xs font-medium rounded">
              {center.category}
            </span>
          </div>
        </div>
        
        {logoUrl && (
          <div className="ml-4">
            <img 
              src={logoUrl} 
              alt={`${center.name} logo`}
              className="h-12 w-12 object-contain rounded"
              onError={(e) => {
                e.currentTarget.style.display = 'none';
              }}
            />
          </div>
        )}
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-4 mb-4">
        <div className="text-center">
          <div className="text-lg font-semibold text-gray-900">{services.length}</div>
          <div className="text-xs text-gray-600 flex items-center justify-center">
            <Users className="h-3 w-3 mr-1" />
            Services
          </div>
        </div>
        <div className="text-center">
          <div className="text-lg font-semibold text-gray-900">{packages.length}</div>
          <div className="text-xs text-gray-600 flex items-center justify-center">
            <Package className="h-3 w-3 mr-1" />
            Packages
          </div>
        </div>
        <div className="text-center">
          <div className="text-lg font-semibold text-gray-900">{images.length}</div>
          <div className="text-xs text-gray-600 flex items-center justify-center">
            <Image className="h-3 w-3 mr-1" />
            Images
          </div>
        </div>
      </div>

      {/* Contact Info */}
      <div className="space-y-2 mb-4">
        {phones.length > 0 && (
          <div className="flex items-center text-sm text-gray-600">
            <Phone className="h-4 w-4 mr-2" />
            <span>{phones[0]}</span>
          </div>
        )}
        {emails.length > 0 && (
          <div className="flex items-center text-sm text-gray-600">
            <Mail className="h-4 w-4 mr-2" />
            <span>{emails[0]}</span>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="flex space-x-2">
        <Link 
          to={`/center/${center.id}`}
          className="btn-primary flex-1 text-center"
        >
          View Details
        </Link>
        {center.url && (
          <a 
            href={center.url} 
            target="_blank" 
            rel="noopener noreferrer"
            className="btn-secondary flex items-center justify-center"
          >
            <ExternalLink className="h-4 w-4" />
          </a>
        )}
      </div>
    </div>
  );
};

export default WellnessCenterCard; 