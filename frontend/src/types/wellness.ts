export interface WellnessCenter {
  id: string;
  name: string;
  type: string;
  category: string;
  location: string;
  url: string;
  contact_info: {
    phone: string[];
    email: string[];
    address: string[];
  };
  services: string[];
  packages: Array<{
    title: string;
    content: string;
    link: string;
  }>;
  treatments: Array<{
    title: string;
    content: string;
    link: string;
  }>;
  testimonials: Array<{
    title: string;
    content: string;
    link: string;
  }>;
  pricing: string[];
  images: string[];
  logos: string[];
  service_categories: Record<string, string[]>;
  pricing_insights: {
    price_range: {
      min: number | null;
      max: number | null;
      average: number | null;
    };
    price_categories: {
      budget: string[];
      mid_range: string[];
      premium: string[];
      luxury: string[];
    };
  };
  data_sources: string[];
  last_updated: string;
  detailed_analysis?: {
    services: string[];
    pricing: string[];
    testimonials: Array<{
      title: string;
      content: string;
      link: string;
    }>;
    images: string[];
    logos: string[];
    contact_info: {
      phone: string[];
      email: string[];
      address: string[];
    };
  };
  consolidated_data?: {
    services: string[];
    packages: Array<{
      title: string;
      content: string;
      link: string;
    }>;
    treatments: Array<{
      title: string;
      content: string;
      link: string;
    }>;
    testimonials: Array<{
      title: string;
      content: string;
      link: string;
    }>;
    pricing: string[];
    images: string[];
    logos: string[];
    contact_info: {
      phone: string[];
      email: string[];
      address: string[];
    };
    consolidated_at: string;
  };
  wordpress_data?: {
    posts: Array<{
      title: string;
      content: string;
      link: string;
    }>;
    pages: Array<{
      title: string;
      content: string;
      link: string;
    }>;
    media: string[];
    categories: string[];
    tags: string[];
    logos: string[];
  };
}

export interface WellnessDataset {
  metadata: {
    created_at: string;
    version: string;
    description: string;
    data_sources: string[];
    cleaned_at: string;
  };
  wellness_centers: WellnessCenter[];
  summary: {
    total_centers: number;
    total_services: number;
    total_packages: number;
    total_treatments: number;
    total_pricing_items: number;
    total_images: number;
    total_logos: number;
    data_quality: {
      centers_with_services: number;
      centers_with_pricing: number;
      centers_with_images: number;
      centers_with_logos: number;
      centers_with_contact: number;
    };
  };
} 