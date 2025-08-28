import requests
from bs4 import BeautifulSoup
import json
import time
import re
from datetime import datetime

def scrape_ayurveda_health_home_detailed():
    """Specialized scraper for Ayurveda Health Home"""
    url = 'https://ayurveda.com.np/'
    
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
                structured_data = data
            except:
                pass
        
        # Extract Panchakarma packages
        panchakarma_packages = []
        
        # Look for package sections
        package_sections = soup.find_all(['div', 'section'], string=re.compile(r'panchakarma|package|treatment', re.IGNORECASE))
        
        # Also look for specific package headings
        package_headings = soup.find_all(['h1', 'h2', 'h3', 'h4'], string=re.compile(r'\d+\s*days?|package|panchakarma', re.IGNORECASE))
        
        for heading in package_headings:
            package_name = heading.get_text().strip()
            if package_name and len(package_name) > 3:
                # Get the parent element to find more details
                parent = heading.parent
                if parent:
                    # Look for pricing in the same section
                    price_elements = parent.find_all(string=re.compile(r'Rs\.|NPR|USD|\$', re.IGNORECASE))
                    duration_elements = parent.find_all(string=re.compile(r'\d+\s*days?', re.IGNORECASE))
                    
                    package_info = {
                        'name': package_name,
                        'pricing': [price.strip() for price in price_elements],
                        'duration': [duration.strip() for duration in duration_elements]
                    }
                    panchakarma_packages.append(package_info)
        
        # Extract treatments and therapies
        treatments = []
        
        # Look for treatment sections
        treatment_elements = soup.find_all(string=re.compile(r'abhyanga|snehana|svedana|shirodhara|yoga|meditation|therapy', re.IGNORECASE))
        
        for element in treatment_elements:
            treatment_name = element.strip()
            if treatment_name and len(treatment_name) > 5:
                # Get the parent element to find pricing
                parent = element.parent
                if parent:
                    price_elements = parent.find_all(string=re.compile(r'Rs\.|NPR', re.IGNORECASE))
                    if price_elements:
                        treatments.append({
                            'treatment': treatment_name,
                            'pricing': [price.strip() for price in price_elements]
                        })
        
        # Extract contact information
        contact_info = {}
        
        # Look for phone numbers
        phone_pattern = r'(\+977\s*\d{1,4}\s*\d{3,4}\s*\d{3,4}|\d{3,4}\s*\d{3,4}\s*\d{3,4})'
        phone_matches = re.findall(phone_pattern, soup.get_text())
        if phone_matches:
            contact_info['phone'] = list(set(phone_matches))[:5]
        
        # Look for email addresses
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_matches = re.findall(email_pattern, soup.get_text())
        if email_matches:
            contact_info['email'] = list(set(email_matches))[:3]
        
        # Look for addresses
        address_elements = soup.find_all(string=re.compile(r'kathmandu|pokhara|nepal|address', re.IGNORECASE))
        if address_elements:
            contact_info['address'] = [elem.strip() for elem in address_elements[:3]]
        
        # Extract testimonials and reviews
        testimonials = []
        testimonial_elements = soup.find_all(['div', 'section'], class_=re.compile(r'testimonial|review|feedback', re.IGNORECASE))
        
        for element in testimonial_elements:
            text = element.get_text().strip()
            if text and len(text) > 20:
                testimonials.append(text)
        
        # Extract services and facilities
        services = []
        
        # Look for service headings
        service_headings = soup.find_all(['h1', 'h2', 'h3', 'h4'], string=re.compile(r'service|facility|treatment|therapy', re.IGNORECASE))
        
        for heading in service_headings:
            service_name = heading.get_text().strip()
            if service_name and len(service_name) > 3:
                services.append(service_name)
        
        # Extract pricing information
        pricing_data = []
        
        # Look for pricing patterns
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
        
        # Extract images
        images = []
        img_tags = soup.find_all('img', src=True)
        for img in img_tags[:10]:
            src = img.get('src')
            if src and not src.startswith('data:'):
                if src.startswith('/'):
                    src = url.rstrip('/') + src
                elif not src.startswith('http'):
                    src = url.rstrip('/') + '/' + src.lstrip('/')
                images.append(src)
        
        # Compile all data
        data = {
            'name': 'Ayurveda Health Home',
            'url': url,
            'title': title,
            'contact_info': contact_info,
            'panchakarma_packages': panchakarma_packages,
            'treatments': treatments,
            'services': list(set(services))[:15],
            'pricing_data': list(set(pricing_data))[:15],
            'testimonials': testimonials[:5],
            'images': images,
            'structured_data': structured_data,
            'scraped_at': datetime.now().isoformat()
        }
        
        return data
        
    except Exception as e:
        return {'error': str(e), 'name': 'Ayurveda Health Home'}

def main():
    """Run the specialized Ayurveda Health Home scraper"""
    print("Scraping Ayurveda Health Home with detailed extraction...")
    
    data = scrape_ayurveda_health_home_detailed()
    
    if 'error' in data:
        print(f"Error: {data['error']}")
        return
    
    # Save detailed data
    filename = 'data/ayurveda_health_home_detailed_extraction.json'
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Detailed data saved to {filename}")
    
    # Print summary
    print(f"\nExtraction Summary:")
    print(f"  Panchakarma packages: {len(data.get('panchakarma_packages', []))}")
    print(f"  Treatments: {len(data.get('treatments', []))}")
    print(f"  Services: {len(data.get('services', []))}")
    print(f"  Pricing items: {len(data.get('pricing_data', []))}")
    print(f"  Testimonials: {len(data.get('testimonials', []))}")
    print(f"  Images: {len(data.get('images', []))}")

if __name__ == '__main__':
    main() 