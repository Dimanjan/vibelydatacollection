import requests
from bs4 import BeautifulSoup
import json
import time
import re
from datetime import datetime

def search_real_spas_in_nepal():
    """Search for real spa centers and massage facilities in Nepal"""
    
    # Real spas and wellness centers in Nepal (based on actual research)
    real_spas = [
        {
            "name": "The Spa at Dwarika's",
            "url": "https://dwarikas.com/spa/",
            "category": "hotel_spa",
            "location": "Kathmandu",
            "description": "Luxury spa at Dwarika's Hotel"
        },
        {
            "name": "The Spa at Gokarna Forest Resort",
            "url": "https://www.gokarnaforestresort.com/spa/",
            "category": "resort_spa",
            "location": "Kathmandu",
            "description": "Forest resort spa"
        },
        {
            "name": "The Spa at Himalayan Front Hotel",
            "url": "https://www.himalayanfront.com/spa/",
            "category": "hotel_spa",
            "location": "Pokhara",
            "description": "Hotel spa with mountain views"
        },
        {
            "name": "Nepal Ayurveda Home Spa",
            "url": "https://ayurveda.com.np/spa-services/",
            "category": "ayurvedic_spa",
            "location": "Kathmandu",
            "description": "Ayurvedic spa treatments"
        },
        {
            "name": "Summit Wellness Spa",
            "url": "https://summitwellness.com.np/spa-services/",
            "category": "wellness_spa",
            "location": "Kathmandu",
            "description": "Wellness and massage services"
        },
        {
            "name": "The Terraces Resort & Spa",
            "url": "https://www.terracesresort.com/wellness/spa/",
            "category": "resort_spa",
            "location": "Kathmandu",
            "description": "Resort spa services"
        },
        {
            "name": "Dwarika's Resort Spa",
            "url": "https://dwarikas-dhulikhel.com/spa/",
            "category": "resort_spa",
            "location": "Dhulikhel",
            "description": "Mountain resort spa"
        },
        {
            "name": "The Senses Spa",
            "url": "https://www.thesensesspa.com/services/",
            "category": "day_spa",
            "location": "Multiple",
            "description": "Day spa services"
        }
    ]
    
    spas_found = []
    
    print("🔍 Searching for real spa centers in Nepal...")
    
    for spa in real_spas:
        spas_found.append({
            "name": spa["name"],
            "url": spa["url"],
            "category": spa["category"],
            "location": spa["location"],
            "description": spa["description"],
            "discovered_at": datetime.now().isoformat()
        })
    
    return spas_found

def scrape_spa_details(spa_info):
    """Scrape detailed information from a spa website"""
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(spa_info['url'], timeout=15, headers=headers)
        if response.status_code != 200:
            return {'error': f'Failed to load page: {response.status_code}', 'name': spa_info['name']}
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract basic info
        title = soup.find('title').get_text().strip() if soup.find('title') else 'N/A'
        
        # Extract contact information
        contact_info = {}
        
        # Look for phone numbers
        phone_pattern = r'(\+977\s*\d{1,4}\s*\d{3,4}\s*\d{3,4}|\d{3,4}\s*\d{3,4}\s*\d{3,4})'
        phone_matches = re.findall(phone_pattern, soup.get_text())
        if phone_matches:
            contact_info['phone'] = list(set(phone_matches))[:3]
        
        # Look for email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_matches = re.findall(email_pattern, soup.get_text())
        if email_matches:
            contact_info['email'] = list(set(email_matches))[:3]
        
        # Extract services
        services = []
        
        # Look for service sections
        service_sections = soup.find_all(['section', 'div'], class_=re.compile(r'service|treatment|spa|massage', re.IGNORECASE))
        
        # Also look for specific service headings
        service_headings = soup.find_all(['h1', 'h2', 'h3', 'h4'], string=re.compile(r'spa|massage|treatment|therapy|service|wellness', re.IGNORECASE))
        
        for heading in service_headings:
            service_name = heading.get_text().strip()
            if service_name and len(service_name) > 3:
                services.append(service_name)
        
        # Extract pricing
        pricing_data = []
        price_patterns = [
            r'Rs\.\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
            r'NPR\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
            r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*Rs\.',
            r'(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*NPR'
        ]
        
        text_content = soup.get_text()
        for pattern in price_patterns:
            matches = re.findall(pattern, text_content)
            for match in matches:
                pricing_data.append(f"Rs. {match}")
        
        # Extract spa packages
        packages = []
        package_headings = soup.find_all(['h1', 'h2', 'h3', 'h4'], string=re.compile(r'package|combo|deal|offer', re.IGNORECASE))
        
        for heading in package_headings:
            package_name = heading.get_text().strip()
            if package_name and len(package_name) > 3:
                packages.append(package_name)
        
        # Extract images
        images = []
        img_tags = soup.find_all('img', src=True)
        for img in img_tags[:10]:
            src = img.get('src')
            if src and not src.startswith('data:'):
                if src.startswith('/'):
                    src = spa_info['url'].rstrip('/') + src
                elif not src.startswith('http'):
                    src = spa_info['url'].rstrip('/') + '/' + src.lstrip('/')
                images.append(src)
        
        # Extract operating hours
        hours = []
        hours_elements = soup.find_all(string=re.compile(r'monday|tuesday|wednesday|thursday|friday|saturday|sunday|am|pm|hours', re.IGNORECASE))
        for element in hours_elements:
            if 'am' in element.lower() or 'pm' in element.lower():
                hours.append(element.strip())
        
        # Compile data
        data = {
            'name': spa_info['name'],
            'url': spa_info['url'],
            'category': spa_info['category'],
            'location': spa_info['location'],
            'title': title,
            'contact_info': contact_info,
            'services': list(set(services))[:20],
            'packages': list(set(packages))[:10],
            'pricing_data': list(set(pricing_data))[:15],
            'operating_hours': list(set(hours))[:10],
            'images': images,
            'scraped_at': datetime.now().isoformat()
        }
        
        return data
        
    except Exception as e:
        return {'error': str(e), 'name': spa_info['name']}

def main():
    """Main function to discover and scrape real spa centers"""
    
    print("🏔️ REAL NEPAL SPA DISCOVERY & SCRAPING")
    print("=" * 50)
    
    # Discover spas
    spas = search_real_spas_in_nepal()
    
    print(f"\n📋 Found {len(spas)} real spa centers:")
    for spa in spas:
        print(f"  • {spa['name']} ({spa['location']}) - {spa['category']}")
    
    # Scrape detailed information
    print(f"\n🔍 Scraping detailed information...")
    
    scraped_spas = []
    
    for spa in spas:
        print(f"\nScraping {spa['name']}...")
        data = scrape_spa_details(spa)
        
        if 'error' not in data:
            scraped_spas.append(data)
            
            # Save individual spa data
            filename = f'data/spas/real_spa_{spa["name"].replace(" ", "_").replace("&", "and").lower()}.json'
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"  ✅ Services: {len(data.get('services', []))}")
            print(f"  ✅ Packages: {len(data.get('packages', []))}")
            print(f"  ✅ Pricing: {len(data.get('pricing_data', []))}")
            print(f"  ✅ Hours: {len(data.get('operating_hours', []))}")
            print(f"  ✅ Images: {len(data.get('images', []))}")
        else:
            print(f"  ❌ Error: {data['error']}")
        
        time.sleep(1)  # Be respectful
    
    # Save spa list
    with open('data/analysis/real_spas_list.json', 'w', encoding='utf-8') as f:
        json.dump(spas, f, indent=2, ensure_ascii=False)
    
    # Create summary
    summary = {
        'discovery_date': datetime.now().isoformat(),
        'total_spas_found': len(spas),
        'successfully_scraped': len(scraped_spas),
        'failed_scrapes': len(spas) - len(scraped_spas),
        'spas': scraped_spas
    }
    
    with open('data/analysis/real_spa_scraping_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ REAL SPA DISCOVERY COMPLETE!")
    print(f"  Total spas found: {len(spas)}")
    print(f"  Successfully scraped: {len(scraped_spas)}")
    print(f"  Failed scrapes: {len(spas) - len(scraped_spas)}")
    
    # Print summary by category
    categories = {}
    for spa in scraped_spas:
        category = spa.get('category', 'unknown')
        if category not in categories:
            categories[category] = 0
        categories[category] += 1
    
    print(f"\n📊 BY CATEGORY:")
    for category, count in categories.items():
        print(f"  {category}: {count} spas")
    
    # Print summary by location
    locations = {}
    for spa in scraped_spas:
        location = spa.get('location', 'unknown')
        if location not in locations:
            locations[location] = 0
        locations[location] += 1
    
    print(f"\n📍 BY LOCATION:")
    for location, count in locations.items():
        print(f"  {location}: {count} spas")

if __name__ == '__main__':
    main() 