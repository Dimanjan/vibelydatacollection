import requests
from bs4 import BeautifulSoup
import json
import time
import re

def extract_contact_info(soup):
    """Extract contact information from the page"""
    contact_info = {}
    
    # Look for phone numbers
    phone_pattern = r'(\+977\s*\d{1,4}\s*\d{3,4}\s*\d{3,4}|\d{3,4}\s*\d{3,4}\s*\d{3,4})'
    phone_matches = re.findall(phone_pattern, soup.get_text())
    if phone_matches:
        contact_info['phone'] = list(set(phone_matches))[:3]  # Limit to 3 unique numbers
    
    # Look for email addresses
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_matches = re.findall(email_pattern, soup.get_text())
    if email_matches:
        contact_info['email'] = list(set(email_matches))[:3]  # Limit to 3 unique emails
    
    # Look for addresses
    address_keywords = ['address', 'location', 'kathmandu', 'pokhara', 'nepal']
    for keyword in address_keywords:
        elements = soup.find_all(text=re.compile(keyword, re.IGNORECASE))
        if elements:
            contact_info['address'] = [elem.strip() for elem in elements[:2]]
            break
    
    return contact_info

def extract_services_and_pricing(soup):
    """Extract services and pricing information"""
    services = []
    pricing = []
    
    # Look for service sections
    service_sections = soup.find_all(['section', 'div'], class_=re.compile(r'service|treatment|package', re.IGNORECASE))
    
    for section in service_sections:
        # Extract headings as services
        headings = section.find_all(['h1', 'h2', 'h3', 'h4'])
        for heading in headings:
            text = heading.get_text().strip()
            if text and len(text) > 3 and len(text) < 100:
                services.append(text)
        
        # Extract pricing information
        price_elements = section.find_all(text=re.compile(r'Rs\.|NPR|USD|\$', re.IGNORECASE))
        for price in price_elements:
            pricing.append(price.strip())
    
    # If no specific sections found, look for general headings
    if not services:
        headings = soup.find_all(['h1', 'h2', 'h3'])
        services = [h.get_text().strip() for h in headings if h.get_text().strip() and len(h.get_text().strip()) > 3]
    
    return services[:15], pricing[:10]  # Limit results

def scrape_resort_detailed(url, name):
    """Scrape detailed information from a resort website"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, timeout=15, headers=headers)
        
        if response.status_code != 200:
            return {
                'name': name,
                'url': url,
                'error': f'Failed to load page: {response.status_code}',
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract basic info
        title = soup.find('title')
        title_text = title.get_text().strip() if title else 'N/A'
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        description = meta_desc.get('content', '') if meta_desc else ''
        
        # Extract contact information
        contact_info = extract_contact_info(soup)
        
        # Extract services and pricing
        services, pricing = extract_services_and_pricing(soup)
        
        # Extract any images
        images = []
        img_tags = soup.find_all('img', src=True)
        for img in img_tags[:5]:  # Limit to 5 images
            src = img.get('src')
            if src and not src.startswith('data:'):
                images.append(src)
        
        data = {
            'name': name,
            'url': url,
            'title': title_text,
            'description': description,
            'contact_info': contact_info,
            'services': services,
            'pricing': pricing,
            'images': images,
            'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return data
        
    except Exception as e:
        return {
            'name': name,
            'url': url,
            'error': str(e),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }

if __name__ == '__main__':
    # Load resorts list
    with open('data/resorts_list.json', 'r') as f:
        resorts = json.load(f)
    
    print("Starting detailed scraping of resorts...")
    
    for resort in resorts:
        print(f"Scraping {resort['name']}...")
        data = scrape_resort_detailed(resort['url'], resort['name'])
        
        # Create filename
        filename = f'data/detailed_{resort["name"].replace(" ", "_").replace("&", "and").lower()}.json'
        
        # Save data
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f'Detailed data saved to {filename}')
        
        # Be respectful to servers
        time.sleep(2)
    
    print("Detailed scraping completed!") 