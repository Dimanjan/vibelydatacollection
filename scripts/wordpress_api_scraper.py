import requests
import json
import time
from datetime import datetime

def scrape_wordpress_api(base_url, name):
    """Scrape data from WordPress REST API endpoints"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json'
        }
        
        print(f"Scraping WordPress API for {name}...")
        
        data = {
            'name': name,
            'base_url': base_url,
            'posts': [],
            'pages': [],
            'categories': [],
            'tags': [],
            'media': [],
            'scraped_at': datetime.now().isoformat()
        }
        
        # Test and scrape different WordPress API endpoints
        endpoints = [
            ('posts', '/wp-json/wp/v2/posts?per_page=100'),
            ('pages', '/wp-json/wp/v2/pages?per_page=100'),
            ('categories', '/wp-json/wp/v2/categories?per_page=100'),
            ('tags', '/wp-json/wp/v2/tags?per_page=100'),
            ('media', '/wp-json/wp/v2/media?per_page=100')
        ]
        
        for endpoint_name, endpoint_url in endpoints:
            full_url = base_url.rstrip('/') + endpoint_url
            try:
                response = requests.get(full_url, timeout=15, headers=headers)
                if response.status_code == 200:
                    endpoint_data = response.json()
                    data[endpoint_name] = endpoint_data
                    print(f"  ✅ {endpoint_name}: {len(endpoint_data)} items")
                else:
                    print(f"  ❌ {endpoint_name}: Status {response.status_code}")
            except Exception as e:
                print(f"  ❌ {endpoint_name}: Error - {str(e)}")
        
        # Extract specific wellness-related content
        wellness_data = {
            'services': [],
            'pricing': [],
            'packages': [],
            'treatments': [],
            'testimonials': [],
            'contact_info': []
        }
        
        # Search through posts and pages for wellness content
        all_content = data.get('posts', []) + data.get('pages', [])
        
        for item in all_content:
            content = item.get('content', {}).get('rendered', '')
            title = item.get('title', {}).get('rendered', '')
            
            # Look for services
            if any(keyword in content.lower() or keyword in title.lower() 
                   for keyword in ['service', 'treatment', 'therapy', 'massage', 'spa']):
                wellness_data['services'].append({
                    'title': title,
                    'content': content[:500] + '...' if len(content) > 500 else content,
                    'date': item.get('date'),
                    'link': item.get('link')
                })
            
            # Look for pricing
            if any(keyword in content.lower() or keyword in title.lower() 
                   for keyword in ['price', 'cost', 'rs.', 'npr', 'rate']):
                wellness_data['pricing'].append({
                    'title': title,
                    'content': content[:500] + '...' if len(content) > 500 else content,
                    'date': item.get('date'),
                    'link': item.get('link')
                })
            
            # Look for packages
            if any(keyword in content.lower() or keyword in title.lower() 
                   for keyword in ['package', 'panchakarma', 'retreat', 'program']):
                wellness_data['packages'].append({
                    'title': title,
                    'content': content[:500] + '...' if len(content) > 500 else content,
                    'date': item.get('date'),
                    'link': item.get('link')
                })
            
            # Look for treatments
            if any(keyword in content.lower() or keyword in title.lower() 
                   for keyword in ['treatment', 'therapy', 'ayurvedic', 'massage']):
                wellness_data['treatments'].append({
                    'title': title,
                    'content': content[:500] + '...' if len(content) > 500 else content,
                    'date': item.get('date'),
                    'link': item.get('link')
                })
            
            # Look for testimonials
            if any(keyword in content.lower() or keyword in title.lower() 
                   for keyword in ['testimonial', 'review', 'feedback', 'experience']):
                wellness_data['testimonials'].append({
                    'title': title,
                    'content': content[:500] + '...' if len(content) > 500 else content,
                    'date': item.get('date'),
                    'link': item.get('link')
                })
            
            # Look for contact info
            if any(keyword in content.lower() or keyword in title.lower() 
                   for keyword in ['contact', 'phone', 'email', 'address', 'location']):
                wellness_data['contact_info'].append({
                    'title': title,
                    'content': content[:500] + '...' if len(content) > 500 else content,
                    'date': item.get('date'),
                    'link': item.get('link')
                })
        
        # Add wellness data to main data
        data['wellness_content'] = wellness_data
        
        return data
        
    except Exception as e:
        return {'error': str(e), 'name': name}

def main():
    """Scrape WordPress APIs for resorts that use WordPress"""
    # Resorts that likely use WordPress (based on our analysis)
    wordpress_resorts = [
        {
            'name': 'Summit Wellness Spa',
            'url': 'https://summitwellness.com.np'
        },
        {
            'name': 'Ayurveda Health Home',
            'url': 'https://ayurveda.com.np'
        }
    ]
    
    print("Starting WordPress API scraping...")
    
    for resort in wordpress_resorts:
        print(f"\nScraping {resort['name']}...")
        data = scrape_wordpress_api(resort['url'], resort['name'])
        
        if 'error' in data:
            print(f"Error: {data['error']}")
            continue
        
        # Save data
        filename = f'data/wordpress_api_{resort["name"].replace(" ", "_").replace("&", "and").lower()}.json'
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"WordPress API data saved to {filename}")
        
        # Print summary
        wellness_content = data.get('wellness_content', {})
        print(f"  Services: {len(wellness_content.get('services', []))}")
        print(f"  Pricing: {len(wellness_content.get('pricing', []))}")
        print(f"  Packages: {len(wellness_content.get('packages', []))}")
        print(f"  Treatments: {len(wellness_content.get('treatments', []))}")
        print(f"  Testimonials: {len(wellness_content.get('testimonials', []))}")
        print(f"  Contact info: {len(wellness_content.get('contact_info', []))}")
        
        time.sleep(2)  # Be respectful to APIs

if __name__ == '__main__':
    main() 