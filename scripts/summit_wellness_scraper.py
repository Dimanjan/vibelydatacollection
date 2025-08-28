import requests
from bs4 import BeautifulSoup
import json
import time
import re
from datetime import datetime

def scrape_summit_wellness_detailed():
    """Specialized scraper for Summit Wellness Spa"""
    url = 'https://summitwellness.com.np/'
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, timeout=15, headers=headers)
        if response.status_code != 200:
            return {'error': f'Failed to load page: {response.status_code}'}
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract basic info
        title = soup.find('title').get_text().strip() if soup.find('title') else 'N/A'
        
        # Extract structured data (JSON-LD)
        structured_data = {}
        structured_scripts = soup.find_all('script', type='application/ld+json')
        for script in structured_scripts:
            try:
                data = json.loads(script.string)
                if '@graph' in data:
                    for item in data['@graph']:
                        if item.get('@type') == 'Organization':
                            structured_data['organization'] = item
                        elif item.get('@type') == 'Place':
                            structured_data['place'] = item
            except:
                pass
        
        # Extract contact information from structured data
        contact_info = {}
        if 'organization' in structured_data:
            org = structured_data['organization']
            if 'address' in org:
                contact_info['address'] = org['address']
            if 'contactPoint' in org:
                contact_info['contact_points'] = org['contactPoint']
        
        # Extract services from the page content
        services = []
        
        # Look for service sections
        service_sections = soup.find_all(['section', 'div'], class_=re.compile(r'service|treatment|package', re.IGNORECASE))
        
        # Also look for specific service headings
        service_headings = soup.find_all(['h1', 'h2', 'h3', 'h4'], string=re.compile(r'massage|spa|treatment|therapy|package', re.IGNORECASE))
        
        for heading in service_headings:
            service_name = heading.get_text().strip()
            if service_name and len(service_name) > 3:
                services.append(service_name)
        
        # Extract pricing information
        pricing_data = []
        
        # Look for pricing patterns in the text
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
        
        # Look for specific pricing sections
        pricing_sections = soup.find_all(['div', 'section'], string=re.compile(r'Rs\.|NPR|price', re.IGNORECASE))
        for section in pricing_sections:
            # Get the parent element to find service names
            parent = section.parent
            if parent:
                service_name = parent.find(['h1', 'h2', 'h3', 'h4'])
                if service_name:
                    service_text = service_name.get_text().strip()
                    price_text = section.get_text().strip()
                    pricing_data.append(f"{service_text}: {price_text}")
        
        # Extract specific massage services and pricing
        massage_services = []
        
        # Look for massage service listings
        massage_elements = soup.find_all(string=re.compile(r'ayurvedic massage|thai massage|deep tissue|swedish massage|hot stone', re.IGNORECASE))
        
        for element in massage_elements:
            # Get the parent element to find pricing
            parent = element.parent
            if parent:
                # Look for pricing in the same section
                price_elements = parent.find_all(string=re.compile(r'Rs\.|NPR', re.IGNORECASE))
                if price_elements:
                    massage_services.append({
                        'service': element.strip(),
                        'pricing': [price.strip() for price in price_elements]
                    })
        
        # Extract opening hours
        opening_hours = []
        hours_elements = soup.find_all(string=re.compile(r'monday|tuesday|wednesday|thursday|friday|saturday|sunday|am|pm', re.IGNORECASE))
        for element in hours_elements:
            if 'am' in element.lower() or 'pm' in element.lower():
                opening_hours.append(element.strip())
        
        # Extract special offers/packages
        special_offers = []
        offer_elements = soup.find_all(string=re.compile(r'special|offer|package|combo|discount', re.IGNORECASE))
        for element in offer_elements:
            if len(element.strip()) > 10:  # Filter out short matches
                special_offers.append(element.strip())
        
        # Extract images
        images = []
        img_tags = soup.find_all('img', src=True)
        for img in img_tags[:10]:  # Limit to 10 images
            src = img.get('src')
            if src and not src.startswith('data:'):
                if src.startswith('/'):
                    src = url.rstrip('/') + src
                elif not src.startswith('http'):
                    src = url.rstrip('/') + '/' + src.lstrip('/')
                images.append(src)
        
        # Compile all data
        data = {
            'name': 'Summit Wellness Spa',
            'url': url,
            'title': title,
            'contact_info': contact_info,
            'services': list(set(services))[:20],  # Remove duplicates and limit
            'pricing_data': list(set(pricing_data))[:15],
            'massage_services': massage_services,
            'opening_hours': list(set(opening_hours))[:10],
            'special_offers': list(set(special_offers))[:10],
            'images': images,
            'structured_data': structured_data,
            'scraped_at': datetime.now().isoformat()
        }
        
        return data
        
    except Exception as e:
        return {'error': str(e), 'name': 'Summit Wellness Spa'}

def main():
    """Run the specialized Summit Wellness scraper"""
    print("Scraping Summit Wellness Spa with detailed extraction...")
    
    data = scrape_summit_wellness_detailed()
    
    if 'error' in data:
        print(f"Error: {data['error']}")
        return
    
    # Save detailed data
    filename = 'data/summit_wellness_detailed_extraction.json'
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Detailed data saved to {filename}")
    
    # Print summary
    print(f"\nExtraction Summary:")
    print(f"  Services found: {len(data.get('services', []))}")
    print(f"  Pricing items: {len(data.get('pricing_data', []))}")
    print(f"  Massage services: {len(data.get('massage_services', []))}")
    print(f"  Opening hours: {len(data.get('opening_hours', []))}")
    print(f"  Special offers: {len(data.get('special_offers', []))}")
    print(f"  Images: {len(data.get('images', []))}")

if __name__ == '__main__':
    main() 