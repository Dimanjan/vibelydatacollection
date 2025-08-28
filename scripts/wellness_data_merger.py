import json
import os
from datetime import datetime
import re

def load_all_wellness_data():
    """Load all wellness data from different sources"""
    
    all_data = {
        'resorts': [],
        'spas': [],
        'consolidated': []
    }
    
    # Load resorts data
    try:
        with open('data/analysis/master_consolidated_data.json', 'r', encoding='utf-8') as f:
            master_data = json.load(f)
            all_data['resorts'] = master_data.get('resorts', [])
    except FileNotFoundError:
        print("⚠️ Master consolidated data not found")
    
    # Load spa data
    try:
        with open('data/analysis/real_spa_scraping_summary.json', 'r', encoding='utf-8') as f:
            spa_data = json.load(f)
            all_data['spas'] = spa_data.get('spas', [])
    except FileNotFoundError:
        print("⚠️ Spa scraping summary not found")
    
    # Load individual spa files (if they exist)
    spa_files = [f for f in os.listdir('data/spas') if f.startswith('real_spa_') and f.endswith('.json')]
    for spa_file in spa_files:
        try:
            with open(f'data/spas/{spa_file}', 'r', encoding='utf-8') as f:
                spa_data = json.load(f)
                if 'error' not in spa_data:
                    # Check if this spa is already in the list
                    existing_spa = next((s for s in all_data['spas'] if s.get('name') == spa_data.get('name')), None)
                    if not existing_spa:
                        all_data['spas'].append(spa_data)
        except Exception as e:
            print(f"⚠️ Error loading {spa_file}: {str(e)}")
    
    return all_data

def categorize_wellness_services(services):
    """Categorize wellness services into specific types"""
    
    categories = {
        'massage': [],
        'spa_treatments': [],
        'ayurvedic': [],
        'yoga_meditation': [],
        'beauty_treatments': [],
        'wellness_packages': [],
        'fitness': [],
        'other': []
    }
    
    for service in services:
        service_lower = service.lower()
        
        if any(word in service_lower for word in ['massage', 'thai', 'swedish', 'deep tissue', 'hot stone']):
            categories['massage'].append(service)
        elif any(word in service_lower for word in ['spa', 'facial', 'body treatment', 'steam', 'sauna']):
            categories['spa_treatments'].append(service)
        elif any(word in service_lower for word in ['ayurvedic', 'panchakarma', 'shirodhara', 'abhyanga']):
            categories['ayurvedic'].append(service)
        elif any(word in service_lower for word in ['yoga', 'meditation', 'pilates', 'mindfulness']):
            categories['yoga_meditation'].append(service)
        elif any(word in service_lower for word in ['beauty', 'manicure', 'pedicure', 'hair', 'makeup']):
            categories['beauty_treatments'].append(service)
        elif any(word in service_lower for word in ['package', 'combo', 'deal', 'retreat']):
            categories['wellness_packages'].append(service)
        elif any(word in service_lower for word in ['fitness', 'gym', 'workout', 'exercise']):
            categories['fitness'].append(service)
        else:
            categories['other'].append(service)
    
    return categories

def extract_pricing_insights(pricing_data):
    """Extract pricing insights from pricing data"""
    
    insights = {
        'price_range': {'min': None, 'max': None, 'average': None},
        'price_categories': {
            'budget': [],      # Rs. 0-1000
            'mid_range': [],   # Rs. 1001-3000
            'premium': [],     # Rs. 3001-5000
            'luxury': []       # Rs. 5000+
        }
    }
    
    prices = []
    
    for price_item in pricing_data:
        # Extract numeric price
        matches = re.findall(r'(\d+)', price_item)
        if matches:
            price = int(matches[0])
            prices.append(price)
            
            # Categorize by price range
            if price <= 1000:
                insights['price_categories']['budget'].append(price_item)
            elif price <= 3000:
                insights['price_categories']['mid_range'].append(price_item)
            elif price <= 5000:
                insights['price_categories']['premium'].append(price_item)
            else:
                insights['price_categories']['luxury'].append(price_item)
    
    if prices:
        insights['price_range']['min'] = min(prices)
        insights['price_range']['max'] = max(prices)
        insights['price_range']['average'] = sum(prices) / len(prices)
    
    return insights

def create_unified_wellness_dataset():
    """Create a unified dataset combining all wellness data"""
    
    print("🏔️ CREATING UNIFIED WELLNESS DATASET")
    print("=" * 50)
    
    # Load all data
    all_data = load_all_wellness_data()
    
    print(f"📊 Data Sources:")
    print(f"  Resorts: {len(all_data['resorts'])}")
    print(f"  Spas: {len(all_data['spas'])}")
    
    # Create unified dataset
    unified_data = {
        'metadata': {
            'created_at': datetime.now().isoformat(),
            'total_wellness_centers': len(all_data['resorts']) + len(all_data['spas']),
            'data_sources': ['resorts', 'spas'],
            'version': '1.0'
        },
        'wellness_centers': [],
        'statistics': {
            'by_category': {},
            'by_location': {},
            'by_service_type': {},
            'pricing_insights': {},
            'data_quality': {}
        }
    }
    
    # Process resorts
    for resort in all_data['resorts']:
        wellness_center = {
            'id': f"resort_{resort['name'].replace(' ', '_').lower()}",
            'name': resort['name'],
            'type': 'resort',
            'category': 'wellness_resort',
            'location': resort.get('basic_info', {}).get('location', 'Unknown'),
            'url': resort.get('basic_info', {}).get('url', ''),
            'contact_info': resort.get('contact_info', {}),
            'services': resort.get('services', []),
            'packages': resort.get('packages', []),
            'treatments': resort.get('treatments', []),
            'testimonials': resort.get('testimonials', []),
            'pricing': resort.get('pricing', []),
            'images': resort.get('images', []),
            'data_sources': resort.get('data_sources', []),
            'service_categories': categorize_wellness_services(resort.get('services', [])),
            'pricing_insights': extract_pricing_insights(resort.get('pricing', [])),
            'scraped_at': resort.get('consolidated_at', '')
        }
        unified_data['wellness_centers'].append(wellness_center)
    
    # Process spas
    for spa in all_data['spas']:
        # Skip if spa doesn't have required fields
        if not spa.get('name'):
            print(f"⚠️ Skipping spa without name: {spa}")
            continue
            
        wellness_center = {
            'id': f"spa_{spa['name'].replace(' ', '_').lower()}",
            'name': spa['name'],
            'type': 'spa',
            'category': spa.get('category', 'day_spa'),
            'location': spa.get('location', 'Unknown'),
            'url': spa.get('url', ''),
            'contact_info': spa.get('contact_info', {}),
            'services': spa.get('services', []),
            'packages': spa.get('packages', []),
            'treatments': [],  # Spas don't have separate treatments field
            'testimonials': [],  # Spas don't have testimonials yet
            'pricing': spa.get('pricing_data', []),
            'images': spa.get('images', []),
            'operating_hours': spa.get('operating_hours', []),
            'data_sources': ['spa_scraping'],
            'service_categories': categorize_wellness_services(spa.get('services', [])),
            'pricing_insights': extract_pricing_insights(spa.get('pricing_data', [])),
            'scraped_at': spa.get('scraped_at', '')
        }
        unified_data['wellness_centers'].append(wellness_center)
    
    # Calculate statistics
    print(f"\n📈 Calculating statistics...")
    
    # By category
    categories = {}
    for center in unified_data['wellness_centers']:
        category = center['category']
        if category not in categories:
            categories[category] = 0
        categories[category] += 1
    unified_data['statistics']['by_category'] = categories
    
    # By location
    locations = {}
    for center in unified_data['wellness_centers']:
        location = center['location']
        if location not in locations:
            locations[location] = 0
        locations[location] += 1
    unified_data['statistics']['by_location'] = locations
    
    # By service type
    service_types = {}
    for center in unified_data['wellness_centers']:
        for service_type, services in center['service_categories'].items():
            if service_type not in service_types:
                service_types[service_type] = 0
            service_types[service_type] += len(services)
    unified_data['statistics']['by_service_type'] = service_types
    
    # Overall pricing insights
    all_pricing = []
    for center in unified_data['wellness_centers']:
        all_pricing.extend(center['pricing'])
    unified_data['statistics']['pricing_insights'] = extract_pricing_insights(all_pricing)
    
    # Data quality metrics
    total_centers = len(unified_data['wellness_centers'])
    centers_with_services = sum(1 for c in unified_data['wellness_centers'] if c['services'])
    centers_with_pricing = sum(1 for c in unified_data['wellness_centers'] if c['pricing'])
    centers_with_contact = sum(1 for c in unified_data['wellness_centers'] if c['contact_info'])
    
    unified_data['statistics']['data_quality'] = {
        'total_centers': total_centers,
        'centers_with_services': centers_with_services,
        'centers_with_pricing': centers_with_pricing,
        'centers_with_contact': centers_with_contact,
        'service_completeness': (centers_with_services / total_centers * 100) if total_centers > 0 else 0,
        'pricing_completeness': (centers_with_pricing / total_centers * 100) if total_centers > 0 else 0,
        'contact_completeness': (centers_with_contact / total_centers * 100) if total_centers > 0 else 0
    }
    
    # Save unified dataset
    with open('data/analysis/unified_wellness_dataset.json', 'w', encoding='utf-8') as f:
        json.dump(unified_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Unified dataset saved to data/analysis/unified_wellness_dataset.json")
    
    # Print summary
    print(f"\n📊 UNIFIED DATASET SUMMARY:")
    print(f"  Total wellness centers: {unified_data['metadata']['total_wellness_centers']}")
    print(f"  Resorts: {len(all_data['resorts'])}")
    print(f"  Spas: {len(all_data['spas'])}")
    
    print(f"\n📍 BY LOCATION:")
    for location, count in locations.items():
        print(f"  {location}: {count} centers")
    
    print(f"\n🏷️ BY CATEGORY:")
    for category, count in categories.items():
        print(f"  {category}: {count} centers")
    
    print(f"\n🛁 BY SERVICE TYPE:")
    for service_type, count in service_types.items():
        if count > 0:
            print(f"  {service_type}: {count} services")
    
    print(f"\n💰 PRICING INSIGHTS:")
    pricing_insights = unified_data['statistics']['pricing_insights']
    if pricing_insights['price_range']['average']:
        print(f"  Average price: Rs. {pricing_insights['price_range']['average']:.0f}")
        print(f"  Price range: Rs. {pricing_insights['price_range']['min']} - Rs. {pricing_insights['price_range']['max']}")
    
    print(f"\n📈 DATA QUALITY:")
    quality = unified_data['statistics']['data_quality']
    print(f"  Service completeness: {quality['service_completeness']:.1f}%")
    print(f"  Pricing completeness: {quality['pricing_completeness']:.1f}%")
    print(f"  Contact completeness: {quality['contact_completeness']:.1f}%")
    
    return unified_data

if __name__ == '__main__':
    create_unified_wellness_dataset() 