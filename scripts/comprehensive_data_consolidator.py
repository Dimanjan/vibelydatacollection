import json
import os
from datetime import datetime
import re

def clean_text(text):
    """Clean and normalize text"""
    if not text:
        return ""
    # Remove HTML tags and normalize whitespace
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'\s+', ' ', text.strip())
    return text

def extract_pricing_from_content(content):
    """Extract pricing information from content"""
    pricing = []
    
    # Look for pricing patterns
    price_patterns = [
        r'Rs\.\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
        r'NPR\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
        r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*Rs\.',
        r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*NPR'
    ]
    
    for pattern in price_patterns:
        matches = re.findall(pattern, content)
        for match in matches:
            pricing.append(f"Rs. {match}")
    
    return list(set(pricing))

def consolidate_resort_data(resort_name):
    """Consolidate all available data for a resort"""
    
    # Define file patterns to look for
    file_patterns = [
        f'detailed_{resort_name.lower().replace(" ", "_").replace("&", "and")}.json',
        f'wordpress_api_{resort_name.lower().replace(" ", "_").replace("&", "and")}.json',
        f'network_analysis_{resort_name.lower().replace(" ", "_").replace("&", "and")}.json',
        f'analysis_{resort_name.lower().replace(" ", "_").replace("&", "and")}.json'
    ]
    
    consolidated_data = {
        'name': resort_name,
        'consolidated_at': datetime.now().isoformat(),
        'basic_info': {},
        'services': [],
        'pricing': [],
        'packages': [],
        'treatments': [],
        'testimonials': [],
        'contact_info': {},
        'images': [],
        'api_data': {},
        'network_analysis': {},
        'data_sources': []
    }
    
    # Load and consolidate data from different sources
    for pattern in file_patterns:
        filepath = f'data/{pattern}'
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                consolidated_data['data_sources'].append(pattern)
                
                # Extract basic info
                if 'title' in data:
                    consolidated_data['basic_info']['title'] = data['title']
                if 'url' in data:
                    consolidated_data['basic_info']['url'] = data['url']
                if 'description' in data:
                    consolidated_data['basic_info']['description'] = data['description']
                
                # Extract contact info
                if 'contact_info' in data:
                    if isinstance(data['contact_info'], dict):
                        consolidated_data['contact_info'].update(data['contact_info'])
                
                # Extract services
                if 'services' in data:
                    if isinstance(data['services'], list):
                        consolidated_data['services'].extend(data['services'])
                
                # Extract pricing
                if 'pricing_data' in data:
                    if isinstance(data['pricing_data'], list):
                        consolidated_data['pricing'].extend(data['pricing_data'])
                elif 'pricing' in data:
                    if isinstance(data['pricing'], list):
                        consolidated_data['pricing'].extend(data['pricing'])
                
                # Extract packages
                if 'panchakarma_packages' in data:
                    if isinstance(data['panchakarma_packages'], list):
                        consolidated_data['packages'].extend(data['panchakarma_packages'])
                elif 'packages' in data:
                    if isinstance(data['packages'], list):
                        consolidated_data['packages'].extend(data['packages'])
                
                # Extract treatments
                if 'treatments' in data:
                    if isinstance(data['treatments'], list):
                        consolidated_data['treatments'].extend(data['treatments'])
                elif 'massage_services' in data:
                    if isinstance(data['massage_services'], list):
                        consolidated_data['treatments'].extend(data['massage_services'])
                
                # Extract testimonials
                if 'testimonials' in data:
                    if isinstance(data['testimonials'], list):
                        consolidated_data['testimonials'].extend(data['testimonials'])
                
                # Extract images
                if 'images' in data:
                    if isinstance(data['images'], list):
                        consolidated_data['images'].extend(data['images'])
                
                # Extract WordPress API data
                if 'wellness_content' in data:
                    wellness = data['wellness_content']
                    
                    # Extract services from WordPress content
                    if 'services' in wellness:
                        for service in wellness['services']:
                            service_text = f"{service.get('title', '')}: {clean_text(service.get('content', ''))}"
                            consolidated_data['services'].append(service_text)
                    
                    # Extract pricing from WordPress content
                    if 'pricing' in wellness:
                        for price_item in wellness['pricing']:
                            content = price_item.get('content', '')
                            pricing = extract_pricing_from_content(content)
                            consolidated_data['pricing'].extend(pricing)
                    
                    # Extract packages from WordPress content
                    if 'packages' in wellness:
                        for package in wellness['packages']:
                            package_info = {
                                'title': package.get('title', ''),
                                'content': clean_text(package.get('content', '')),
                                'link': package.get('link', '')
                            }
                            consolidated_data['packages'].append(package_info)
                    
                    # Extract treatments from WordPress content
                    if 'treatments' in wellness:
                        for treatment in wellness['treatments']:
                            treatment_info = {
                                'title': treatment.get('title', ''),
                                'content': clean_text(treatment.get('content', '')),
                                'link': treatment.get('link', '')
                            }
                            consolidated_data['treatments'].append(treatment_info)
                    
                    # Extract testimonials from WordPress content
                    if 'testimonials' in wellness:
                        for testimonial in wellness['testimonials']:
                            testimonial_info = {
                                'title': testimonial.get('title', ''),
                                'content': clean_text(testimonial.get('content', '')),
                                'link': testimonial.get('link', '')
                            }
                            consolidated_data['testimonials'].append(testimonial_info)
                
                # Extract network analysis data
                if 'potential_apis' in data:
                    consolidated_data['network_analysis']['potential_apis'] = data['potential_apis']
                if 'ajax_endpoints' in data:
                    consolidated_data['network_analysis']['ajax_endpoints'] = data['ajax_endpoints']
                
            except Exception as e:
                print(f"Error loading {pattern}: {str(e)}")
    
    # Clean and deduplicate data
    consolidated_data['services'] = list(set([clean_text(s) for s in consolidated_data['services'] if s]))
    consolidated_data['pricing'] = list(set([clean_text(p) for p in consolidated_data['pricing'] if p]))
    consolidated_data['images'] = list(set([img for img in consolidated_data['images'] if img]))
    
    # Remove duplicates from packages, treatments, and testimonials
    seen_packages = set()
    unique_packages = []
    for package in consolidated_data['packages']:
        if isinstance(package, dict):
            key = package.get('title', '')
        else:
            key = str(package)
        if key not in seen_packages:
            seen_packages.add(key)
            unique_packages.append(package)
    consolidated_data['packages'] = unique_packages
    
    seen_treatments = set()
    unique_treatments = []
    for treatment in consolidated_data['treatments']:
        if isinstance(treatment, dict):
            key = treatment.get('title', '')
        else:
            key = str(treatment)
        if key not in seen_treatments:
            seen_treatments.add(key)
            unique_treatments.append(treatment)
    consolidated_data['treatments'] = unique_treatments
    
    seen_testimonials = set()
    unique_testimonials = []
    for testimonial in consolidated_data['testimonials']:
        if isinstance(testimonial, dict):
            key = testimonial.get('title', '')
        else:
            key = str(testimonial)
        if key not in seen_testimonials:
            seen_testimonials.add(key)
            unique_testimonials.append(testimonial)
    consolidated_data['testimonials'] = unique_testimonials
    
    return consolidated_data

def main():
    """Consolidate data for all resorts"""
    # Load resorts list
    with open('data/resorts_list.json', 'r') as f:
        resorts = json.load(f)
    
    print("Starting comprehensive data consolidation...")
    
    all_consolidated_data = []
    
    for resort in resorts:
        print(f"\nConsolidating data for {resort['name']}...")
        
        consolidated_data = consolidate_resort_data(resort['name'])
        
        # Save individual resort consolidated data
        filename = f'data/consolidated_{resort["name"].replace(" ", "_").replace("&", "and").lower()}.json'
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(consolidated_data, f, indent=2, ensure_ascii=False)
        
        print(f"Consolidated data saved to {filename}")
        
        # Print summary
        print(f"  Services: {len(consolidated_data['services'])}")
        print(f"  Pricing items: {len(consolidated_data['pricing'])}")
        print(f"  Packages: {len(consolidated_data['packages'])}")
        print(f"  Treatments: {len(consolidated_data['treatments'])}")
        print(f"  Testimonials: {len(consolidated_data['testimonials'])}")
        print(f"  Images: {len(consolidated_data['images'])}")
        print(f"  Data sources: {len(consolidated_data['data_sources'])}")
        
        all_consolidated_data.append(consolidated_data)
    
    # Create master consolidated file
    master_data = {
        'consolidation_date': datetime.now().isoformat(),
        'total_resorts': len(all_consolidated_data),
        'resorts': all_consolidated_data,
        'summary': {
            'total_services': sum(len(r['services']) for r in all_consolidated_data),
            'total_pricing_items': sum(len(r['pricing']) for r in all_consolidated_data),
            'total_packages': sum(len(r['packages']) for r in all_consolidated_data),
            'total_treatments': sum(len(r['treatments']) for r in all_consolidated_data),
            'total_testimonials': sum(len(r['testimonials']) for r in all_consolidated_data),
            'total_images': sum(len(r['images']) for r in all_consolidated_data)
        }
    }
    
    # Save master consolidated file
    with open('data/master_consolidated_data.json', 'w', encoding='utf-8') as f:
        json.dump(master_data, f, indent=2, ensure_ascii=False)
    
    print(f"\nMaster consolidated data saved to data/master_consolidated_data.json")
    print(f"Total resorts processed: {len(all_consolidated_data)}")
    print(f"Total services: {master_data['summary']['total_services']}")
    print(f"Total pricing items: {master_data['summary']['total_pricing_items']}")
    print(f"Total packages: {master_data['summary']['total_packages']}")
    print(f"Total treatments: {master_data['summary']['total_treatments']}")
    print(f"Total testimonials: {master_data['summary']['total_testimonials']}")
    print(f"Total images: {master_data['summary']['total_images']}")

if __name__ == '__main__':
    main() 