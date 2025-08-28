import requests
from bs4 import BeautifulSoup
import json
import time
import re
import os
from datetime import datetime

def clean_text(text):
    """Clean and normalize text"""
    if not text:
        return ""
    # Remove extra whitespace and normalize
    text = re.sub(r'\s+', ' ', text.strip())
    return text

def extract_contact_info(soup):
    """Extract contact information from the page"""
    contact_info = {}
    
    # Look for phone numbers (Nepal format)
    phone_pattern = r'(\+977\s*\d{1,4}\s*\d{3,4}\s*\d{3,4}|\d{3,4}\s*\d{3,4}\s*\d{3,4})'
    phone_matches = re.findall(phone_pattern, soup.get_text())
    if phone_matches:
        contact_info['phone'] = list(set([clean_text(phone) for phone in phone_matches]))[:3]
    
    # Look for email addresses
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_matches = re.findall(email_pattern, soup.get_text())
    if email_matches:
        contact_info['email'] = list(set(email_matches))[:3]
    
    # Look for addresses
    address_keywords = ['address', 'location', 'kathmandu', 'pokhara', 'nepal']
    for keyword in address_keywords:
        elements = soup.find_all(string=re.compile(keyword, re.IGNORECASE))
        if elements:
            contact_info['address'] = [clean_text(elem) for elem in elements[:2]]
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
            text = clean_text(heading.get_text())
            if text and len(text) > 3 and len(text) < 100:
                services.append(text)
        
        # Extract pricing information
        price_elements = section.find_all(string=re.compile(r'Rs\.|NPR|USD|\$', re.IGNORECASE))
        for price in price_elements:
            pricing.append(clean_text(price))
    
    # If no specific sections found, look for general headings
    if not services:
        headings = soup.find_all(['h1', 'h2', 'h3'])
        services = [clean_text(h.get_text()) for h in headings if h.get_text().strip() and len(h.get_text().strip()) > 3]
    
    return services[:15], pricing[:10]

def extract_pricing_details(soup):
    """Extract detailed pricing information"""
    pricing_details = []
    
    # Look for pricing tables or lists
    price_patterns = [
        r'Rs\.\s*\d{1,3}(?:,\d{3})*(?:\.\d{2})?',
        r'NPR\s*\d{1,3}(?:,\d{3})*(?:\.\d{2})?',
        r'\$\s*\d{1,3}(?:,\d{3})*(?:\.\d{2})?'
    ]
    
    for pattern in price_patterns:
        matches = re.findall(pattern, soup.get_text())
        pricing_details.extend(matches)
    
    return list(set(pricing_details))[:10]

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
                'timestamp': datetime.now().isoformat()
            }
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Extract basic info
        title = soup.find('title')
        title_text = clean_text(title.get_text()) if title else 'N/A'
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        description = meta_desc.get('content', '') if meta_desc else ''
        
        # Extract contact information
        contact_info = extract_contact_info(soup)
        
        # Extract services and pricing
        services, pricing = extract_services_and_pricing(soup)
        
        # Extract detailed pricing
        pricing_details = extract_pricing_details(soup)
        
        # Extract images
        images = []
        img_tags = soup.find_all('img', src=True)
        for img in img_tags[:5]:
            src = img.get('src')
            if src and not src.startswith('data:'):
                # Convert relative URLs to absolute
                if src.startswith('/'):
                    src = url.rstrip('/') + src
                elif not src.startswith('http'):
                    src = url.rstrip('/') + '/' + src.lstrip('/')
                images.append(src)
        
        data = {
            'name': name,
            'url': url,
            'title': title_text,
            'description': clean_text(description),
            'contact_info': contact_info,
            'services': services,
            'pricing': pricing,
            'pricing_details': pricing_details,
            'images': images,
            'scraped_at': datetime.now().isoformat()
        }
        
        return data
        
    except Exception as e:
        return {
            'name': name,
            'url': url,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }

def main():
    """Main function to scrape all resorts"""
    # Ensure data directory exists
    os.makedirs('data', exist_ok=True)
    
    # Load resorts list
    try:
        with open('data/resorts_list.json', 'r', encoding='utf-8') as f:
            resorts = json.load(f)
    except FileNotFoundError:
        print("Error: resorts_list.json not found in data/ directory")
        return
    
    print(f"Starting detailed scraping of {len(resorts)} resorts...")
    
    successful_scrapes = 0
    failed_scrapes = 0
    
    for resort in resorts:
        print(f"Scraping {resort['name']}...")
        data = scrape_resort_detailed(resort['url'], resort['name'])
        
        # Create filename
        safe_name = re.sub(r'[^\w\s-]', '', resort['name']).strip().lower()
        safe_name = re.sub(r'[-\s]+', '_', safe_name)
        filename = f'data/detailed_{safe_name}.json'
        
        # Save data
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            if 'error' in data:
                print(f'  ❌ Failed: {data["error"]}')
                failed_scrapes += 1
            else:
                print(f'  ✅ Success: {len(data.get("services", []))} services, {len(data.get("pricing_details", []))} pricing items')
                successful_scrapes += 1
                
        except Exception as e:
            print(f'  ❌ Error saving data: {e}')
            failed_scrapes += 1
        
        # Be respectful to servers
        time.sleep(2)
    
    print(f"\nScraping completed!")
    print(f"Successful: {successful_scrapes}")
    print(f"Failed: {failed_scrapes}")

if __name__ == '__main__':
    main() 