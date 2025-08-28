#!/usr/bin/env python3
"""
Master Data Unifier - Comprehensive Wellness Data Merger
========================================================

This script creates a unified master dataset by combining the most important
information from all data sources including:
- Basic scraping data
- Detailed analysis results
- Consolidated data
- WordPress API data
- Network analysis data
- Market analysis reports

The output is a comprehensive JSON file with all wellness centers and their
complete information from all sources.
"""

import json
import os
import re
from datetime import datetime
from collections import defaultdict

def load_json_file(filepath):
    """Load JSON file with error handling"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"⚠️ Error loading {filepath}: {str(e)}")
        return None

def extract_clean_text(text):
    """Extract clean text from HTML content"""
    if not text:
        return ""
    
    # Remove HTML tags
    clean = re.sub(r'<[^>]+>', '', text)
    # Remove extra whitespace
    clean = re.sub(r'\s+', ' ', clean)
    # Remove special characters but keep basic punctuation
    clean = re.sub(r'[^\w\s\.\,\!\?\-\:\;\(\)]', '', clean)
    return clean.strip()

def extract_contact_info(data):
    """Extract and standardize contact information"""
    contact = {
        'phone': [],
        'email': [],
        'address': [],
        'website': '',
        'social_media': []
    }
    
    # Extract from various possible locations
    if isinstance(data, dict):
        # Direct contact_info
        if 'contact_info' in data:
            contact_info = data['contact_info']
            if isinstance(contact_info, dict):
                contact['phone'].extend(contact_info.get('phone', []))
                contact['email'].extend(contact_info.get('email', []))
                contact['address'].extend(contact_info.get('address', []))
        
        # Basic info
        if 'basic_info' in data:
            basic_info = data['basic_info']
            if isinstance(basic_info, dict):
                contact['website'] = basic_info.get('url', '')
        
        # Direct fields
        contact['phone'].extend(data.get('phone', []))
        contact['email'].extend(data.get('email', []))
        contact['address'].extend(data.get('address', []))
        contact['website'] = contact['website'] or data.get('url', '')
    
    # Remove duplicates and empty values
    contact['phone'] = list(set(filter(None, contact['phone'])))
    contact['email'] = list(set(filter(None, contact['email'])))
    contact['address'] = list(set(filter(None, contact['address'])))
    
    return contact

def extract_services(data):
    """Extract and clean services information"""
    services = []
    
    if isinstance(data, dict):
        # Direct services
        if 'services' in data:
            services.extend(data['services'])
        
        # From packages
        if 'packages' in data:
            for package in data['packages']:
                if isinstance(package, dict) and 'title' in package:
                    services.append(package['title'])
        
        # From treatments
        if 'treatments' in data:
            for treatment in data['treatments']:
                if isinstance(treatment, dict) and 'title' in treatment:
                    services.append(treatment['title'])
    
    # Clean and deduplicate services
    cleaned_services = []
    for service in services:
        if isinstance(service, str):
            clean_service = extract_clean_text(service)
            if clean_service and len(clean_service) > 10:  # Filter out very short entries
                cleaned_services.append(clean_service)
    
    return list(set(cleaned_services))

def extract_pricing(data):
    """Extract pricing information"""
    pricing = []
    
    if isinstance(data, dict):
        # Direct pricing
        if 'pricing' in data:
            pricing.extend(data['pricing'])
        
        # From pricing_data
        if 'pricing_data' in data:
            pricing.extend(data['pricing_data'])
        
        # From pricing_details
        if 'pricing_details' in data:
            pricing.extend(data['pricing_details'])
        
        # From massage_services (structured pricing)
        if 'massage_services' in data:
            for service in data['massage_services']:
                if isinstance(service, dict):
                    service_pricing = service.get('pricing', [])
                    if isinstance(service_pricing, list):
                        pricing.extend(service_pricing)
                    elif isinstance(service_pricing, str):
                        pricing.append(service_pricing)
        
        # From packages (extract prices from package titles/content)
        if 'packages' in data:
            for package in data['packages']:
                if isinstance(package, dict):
                    content = package.get('content', '') + package.get('title', '')
                    # Look for price patterns
                    price_matches = re.findall(r'Rs\.?\s*(\d+(?:,\d+)*)', content, re.IGNORECASE)
                    pricing.extend([f"Rs. {price}" for price in price_matches])
        
        # From treatments (extract prices from treatment content)
        if 'treatments' in data:
            for treatment in data['treatments']:
                if isinstance(treatment, dict):
                    content = treatment.get('content', '') + treatment.get('title', '')
                    # Look for price patterns
                    price_matches = re.findall(r'Rs\.?\s*(\d+(?:,\d+)*)', content, re.IGNORECASE)
                    pricing.extend([f"Rs. {price}" for price in price_matches])
        
        # From services (extract prices from service descriptions)
        if 'services' in data:
            for service in data['services']:
                if isinstance(service, str):
                    # Look for price patterns in service descriptions
                    price_matches = re.findall(r'Rs\.?\s*(\d+(?:,\d+)*)', service, re.IGNORECASE)
                    pricing.extend([f"Rs. {price}" for price in price_matches])
    
    return list(set(filter(None, pricing)))

def extract_testimonials(data):
    """Extract testimonials and reviews"""
    testimonials = []
    
    if isinstance(data, dict):
        # Direct testimonials
        if 'testimonials' in data:
            for testimonial in data['testimonials']:
                if isinstance(testimonial, dict):
                    content = testimonial.get('content', '')
                    if content:
                        clean_content = extract_clean_text(content)
                        if clean_content and len(clean_content) > 20:
                            testimonials.append({
                                'content': clean_content,
                                'source': testimonial.get('title', ''),
                                'link': testimonial.get('link', '')
                            })
    
    return testimonials

def extract_images(data):
    """Extract image URLs"""
    images = []
    
    if isinstance(data, dict):
        # Direct images
        if 'images' in data:
            images.extend(data['images'])
        
        # From packages and treatments
        for key in ['packages', 'treatments']:
            if key in data:
                for item in data[key]:
                    if isinstance(item, dict):
                        content = item.get('content', '')
                        # Extract image URLs from content
                        img_matches = re.findall(r'src=["\']([^"\']+\.(?:jpg|jpeg|png|gif|webp))["\']', content, re.IGNORECASE)
                        images.extend(img_matches)
    
    return list(set(filter(None, images)))

def extract_logos(data):
    """Extract logo URLs from various sources"""
    logos = []
    
    if isinstance(data, dict):
        # From structured_data.organization.logo
        if 'structured_data' in data:
            structured = data['structured_data']
            if isinstance(structured, dict):
                # Direct structured data
                if 'organization' in structured and isinstance(structured['organization'], dict):
                    org = structured['organization']
                    if 'logo' in org and isinstance(org['logo'], dict):
                        logo = org['logo']
                        if 'url' in logo:
                            logos.append(logo['url'])
                        if 'contentUrl' in logo:
                            logos.append(logo['contentUrl'])
            elif isinstance(structured, str):
                # Structured data as JSON string
                try:
                    import json
                    parsed = json.loads(structured)
                    if isinstance(parsed, dict) and '@graph' in parsed:
                        for item in parsed['@graph']:
                            if isinstance(item, dict) and item.get('@type') == 'Organization':
                                if 'logo' in item and isinstance(item['logo'], dict):
                                    logo = item['logo']
                                    if 'url' in logo:
                                        logos.append(logo['url'])
                                    if 'contentUrl' in logo:
                                        logos.append(logo['contentUrl'])
                except (json.JSONDecodeError, KeyError):
                    pass
        
        # From images array (look for logo-like filenames)
        if 'images' in data:
            for img in data['images']:
                if isinstance(img, str) and any(keyword in img.lower() for keyword in ['logo', 'brand', 'icon']):
                    logos.append(img)
        
        # From WordPress content (extract logo URLs from HTML)
        for key in ['posts', 'pages']:
            if key in data:
                for item in data[key]:
                    if isinstance(item, dict):
                        content = item.get('content', '')
                        if isinstance(content, str):
                            # Look for logo URLs in content
                            logo_matches = re.findall(r'src=["\']([^"\']*(?:logo|brand|icon)[^"\']*\.(?:jpg|jpeg|png|gif|webp|svg))["\']', content, re.IGNORECASE)
                            logos.extend(logo_matches)
    
    return list(set(filter(None, logos)))

def extract_wordpress_data(wordpress_file):
    """Extract important information from WordPress API data"""
    wordpress_data = load_json_file(wordpress_file)
    if not wordpress_data:
        return {}
    
    extracted = {
        'posts': [],
        'pages': [],
        'media': [],
        'categories': [],
        'tags': [],
        'logos': extract_logos(wordpress_data)  # Extract logos from WordPress data
    }
    
    # Extract posts (limit to most recent and relevant)
    if 'posts' in wordpress_data:
        for post in wordpress_data['posts'][:20]:  # Limit to 20 most recent
            if isinstance(post, dict):
                extracted['posts'].append({
                    'title': post.get('title', {}).get('rendered', ''),
                    'content': extract_clean_text(post.get('content', {}).get('rendered', '')),
                    'date': post.get('date', ''),
                    'link': post.get('link', '')
                })
    
    # Extract pages
    if 'pages' in wordpress_data:
        for page in wordpress_data['pages'][:10]:  # Limit to 10 pages
            if isinstance(page, dict):
                extracted['pages'].append({
                    'title': page.get('title', {}).get('rendered', ''),
                    'content': extract_clean_text(page.get('content', {}).get('rendered', '')),
                    'link': page.get('link', '')
                })
    
    # Extract media
    if 'media' in wordpress_data:
        for media in wordpress_data['media'][:10]:  # Limit to 10 media items
            if isinstance(media, dict):
                extracted['media'].append({
                    'url': media.get('source_url', ''),
                    'title': media.get('title', {}).get('rendered', ''),
                    'alt_text': media.get('alt_text', '')
                })
    
    return extracted

def extract_network_data(network_file):
    """Extract important network analysis data"""
    network_data = load_json_file(network_file)
    if not network_data:
        return {}
    
    extracted = {
        'ajax_requests': [],
        'api_endpoints': [],
        'external_scripts': [],
        'forms': []
    }
    
    # Extract AJAX requests
    if 'ajax_requests' in network_data:
        extracted['ajax_requests'] = network_data['ajax_requests'][:10]  # Limit to 10
    
    # Extract API endpoints
    if 'api_endpoints' in network_data:
        extracted['api_endpoints'] = network_data['api_endpoints'][:10]  # Limit to 10
    
    # Extract external scripts
    if 'external_scripts' in network_data:
        extracted['external_scripts'] = network_data['external_scripts'][:10]  # Limit to 10
    
    # Extract forms
    if 'forms' in network_data:
        extracted['forms'] = network_data['forms'][:5]  # Limit to 5
    
    return extracted

def create_master_unified_dataset():
    """Create the master unified dataset from all sources"""
    
    print("🏔️ CREATING MASTER UNIFIED WELLNESS DATASET")
    print("=" * 60)
    
    master_data = {
        'metadata': {
            'created_at': datetime.now().isoformat(),
            'version': '2.0',
            'description': 'Master unified dataset combining all wellness data sources',
            'data_sources': [
                'basic_scraping',
                'detailed_analysis', 
                'consolidated_data',
                'wordpress_api',
                'network_analysis',
                'market_reports'
            ]
        },
        'wellness_centers': [],
        'market_insights': {},
        'statistics': {}
    }
    
    # Load existing unified dataset as base
    unified_base = load_json_file('data/analysis/unified_wellness_dataset.json')
    if unified_base and 'wellness_centers' in unified_base:
        print(f"📊 Loaded base unified dataset with {len(unified_base['wellness_centers'])} centers")
        
        for center in unified_base['wellness_centers']:
            center_name = center.get('name', 'Unknown')
            print(f"🔄 Processing: {center_name}")
            
            # Create enhanced center entry
            enhanced_center = {
                'id': center.get('id', ''),
                'name': center_name,
                'type': center.get('type', ''),
                'category': center.get('category', ''),
                'location': center.get('location', ''),
                'url': center.get('url', ''),
                'contact_info': center.get('contact_info', {}),
                'services': center.get('services', []),
                'packages': center.get('packages', []),
                'treatments': center.get('treatments', []),
                'testimonials': center.get('testimonials', []),
                'pricing': center.get('pricing', []),
                'images': center.get('images', []),
                'logos': [],  # New field for logo URLs
                'service_categories': center.get('service_categories', {}),
                'pricing_insights': center.get('pricing_insights', {}),
                'scraped_at': center.get('scraped_at', ''),
                'data_sources': center.get('data_sources', []),
                
                # Enhanced data from other sources
                'detailed_analysis': {},
                'consolidated_data': {},
                'wordpress_data': {},
                'network_data': {},
                'market_positioning': {}
            }
            
            # Load detailed analysis data
            safe_name = center_name.lower().replace(' ', '_').replace('&', 'and').replace("'", '')
            
            # Try different file naming patterns (prioritize detailed extraction files)
            analysis_files = [
                f"data/analysis/{safe_name}_detailed_extraction.json",
                f"data/analysis/detailed_{safe_name}.json",
                f"data/analysis/analysis_{safe_name}.json"
            ]
            
            analysis_data = None
            for analysis_file in analysis_files:
                analysis_data = load_json_file(analysis_file)
                if analysis_data:
                    print(f"    📄 Found analysis data: {analysis_file}")
                    break
            
            if analysis_data:
                enhanced_center['detailed_analysis'] = {
                    'services': extract_services(analysis_data),
                    'pricing': extract_pricing(analysis_data),
                    'testimonials': extract_testimonials(analysis_data),
                    'images': extract_images(analysis_data),
                    'logos': extract_logos(analysis_data),
                    'contact_info': extract_contact_info(analysis_data)
                }
                enhanced_center['data_sources'].append('detailed_analysis')
            
            # Load consolidated data
            consolidated_file = f"data/consolidated/consolidated_{safe_name}.json"
            consolidated_data = load_json_file(consolidated_file)
            if consolidated_data:
                enhanced_center['consolidated_data'] = {
                    'services': extract_services(consolidated_data),
                    'packages': consolidated_data.get('packages', []),
                    'treatments': consolidated_data.get('treatments', []),
                    'testimonials': extract_testimonials(consolidated_data),
                    'pricing': extract_pricing(consolidated_data),
                    'images': extract_images(consolidated_data),
                    'logos': extract_logos(consolidated_data),
                    'contact_info': extract_contact_info(consolidated_data),
                    'consolidated_at': consolidated_data.get('consolidated_at', '')
                }
                enhanced_center['data_sources'].append('consolidated_data')
            
            # Load WordPress data (if available)
            wordpress_file = f"data/wordpress/wordpress_api_{safe_name}.json"
            if os.path.exists(wordpress_file):
                wordpress_data = extract_wordpress_data(wordpress_file)
                if wordpress_data:
                    enhanced_center['wordpress_data'] = wordpress_data
                    enhanced_center['data_sources'].append('wordpress_api')
            
            # Load network analysis data
            network_file = f"data/network/network_analysis_{safe_name}.json"
            network_data = extract_network_data(network_file)
            if network_data:
                enhanced_center['network_data'] = network_data
                enhanced_center['data_sources'].append('network_analysis')
            
            # Consolidate logos from all sources
            all_logos = []
            
            # From detailed analysis
            if enhanced_center['detailed_analysis'].get('logos'):
                all_logos.extend(enhanced_center['detailed_analysis']['logos'])
            
            # From consolidated data
            if enhanced_center['consolidated_data'].get('logos'):
                all_logos.extend(enhanced_center['consolidated_data']['logos'])
            
            # From WordPress data
            if enhanced_center['wordpress_data'].get('logos'):
                all_logos.extend(enhanced_center['wordpress_data']['logos'])
            
            # Remove duplicates and set the main logos field
            enhanced_center['logos'] = list(set(filter(None, all_logos)))
            
            # Remove duplicates from data sources
            enhanced_center['data_sources'] = list(set(enhanced_center['data_sources']))
            
            master_data['wellness_centers'].append(enhanced_center)
    
    # Load market insights
    market_report = load_json_file('data/analysis/nepal_wellness_market_report.json')
    if market_report:
        master_data['market_insights'] = {
            'market_overview': market_report.get('market_overview', {}),
            'service_landscape': market_report.get('service_landscape', {}),
            'pricing_landscape': market_report.get('pricing_landscape', {}),
            'competitive_landscape': market_report.get('competitive_landscape', {}),
            'growth_opportunities': market_report.get('growth_opportunities', {})
        }
    
    # Calculate comprehensive statistics
    print(f"\n📈 Calculating comprehensive statistics...")
    
    stats = {
        'total_centers': len(master_data['wellness_centers']),
        'by_type': defaultdict(int),
        'by_category': defaultdict(int),
        'by_location': defaultdict(int),
        'data_sources': defaultdict(int),
        'service_completeness': 0,
        'pricing_completeness': 0,
        'contact_completeness': 0,
        'total_services': 0,
        'total_packages': 0,
        'total_treatments': 0,
        'total_testimonials': 0,
        'total_images': 0
    }
    
    for center in master_data['wellness_centers']:
        # Count by type and category
        stats['by_type'][center.get('type', 'unknown')] += 1
        stats['by_category'][center.get('category', 'unknown')] += 1
        stats['by_location'][center.get('location', 'unknown')] += 1
        
        # Count data sources
        for source in center.get('data_sources', []):
            stats['data_sources'][source] += 1
        
        # Count services and content
        stats['total_services'] += len(center.get('services', []))
        stats['total_packages'] += len(center.get('packages', []))
        stats['total_treatments'] += len(center.get('treatments', []))
        stats['total_testimonials'] += len(center.get('testimonials', []))
        stats['total_images'] += len(center.get('images', []))
        
        # Calculate completeness
        if center.get('services'):
            stats['service_completeness'] += 1
        if center.get('pricing'):
            stats['pricing_completeness'] += 1
        if center.get('contact_info'):
            stats['contact_completeness'] += 1
    
    # Convert to percentages
    total_centers = stats['total_centers']
    if total_centers > 0:
        stats['service_completeness'] = (stats['service_completeness'] / total_centers) * 100
        stats['pricing_completeness'] = (stats['pricing_completeness'] / total_centers) * 100
        stats['contact_completeness'] = (stats['contact_completeness'] / total_centers) * 100
    
    # Convert defaultdict to regular dict
    stats['by_type'] = dict(stats['by_type'])
    stats['by_category'] = dict(stats['by_category'])
    stats['by_location'] = dict(stats['by_location'])
    stats['data_sources'] = dict(stats['data_sources'])
    
    master_data['statistics'] = stats
    
    # Save master dataset
    output_file = 'data/analysis/master_unified_wellness_dataset.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(master_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Master unified dataset saved to {output_file}")
    
    # Print comprehensive summary
    print(f"\n📊 MASTER DATASET SUMMARY:")
    print(f"  Total wellness centers: {stats['total_centers']}")
    print(f"  Total services: {stats['total_services']}")
    print(f"  Total packages: {stats['total_packages']}")
    print(f"  Total treatments: {stats['total_treatments']}")
    print(f"  Total testimonials: {stats['total_testimonials']}")
    print(f"  Total images: {stats['total_images']}")
    
    print(f"\n📍 BY TYPE:")
    for center_type, count in stats['by_type'].items():
        print(f"  {center_type}: {count} centers")
    
    print(f"\n🏷️ BY CATEGORY:")
    for category, count in stats['by_category'].items():
        print(f"  {category}: {count} centers")
    
    print(f"\n📍 BY LOCATION:")
    for location, count in stats['by_location'].items():
        print(f"  {location}: {count} centers")
    
    print(f"\n📊 DATA SOURCES:")
    for source, count in stats['data_sources'].items():
        print(f"  {source}: {count} centers")
    
    print(f"\n📈 DATA QUALITY:")
    print(f"  Service completeness: {stats['service_completeness']:.1f}%")
    print(f"  Pricing completeness: {stats['pricing_completeness']:.1f}%")
    print(f"  Contact completeness: {stats['contact_completeness']:.1f}%")
    
    print(f"\n🎯 MARKET INSIGHTS:")
    if master_data['market_insights']:
        print(f"  Market overview: ✅ Available")
        print(f"  Service landscape: ✅ Available")
        print(f"  Pricing landscape: ✅ Available")
        print(f"  Competitive analysis: ✅ Available")
        print(f"  Growth opportunities: ✅ Available")
    
    return master_data

if __name__ == "__main__":
    create_master_unified_dataset() 