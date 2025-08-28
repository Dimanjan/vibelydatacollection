#!/usr/bin/env python3
"""
Data Cleaner for Master Unified Wellness Dataset
Cleans up the master dataset by removing HTML, duplicates, and improving data quality
"""

import json
import re
import html
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def clean_html_content(text):
    """Remove HTML tags and clean up text content"""
    if not isinstance(text, str):
        return ""
    
    # Decode HTML entities
    text = html.unescape(text)
    
    # Remove HTML tags
    soup = BeautifulSoup(text, 'html.parser')
    text = soup.get_text(separator=' ', strip=True)
    
    # Clean up whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def is_valid_service(service):
    """Check if a service entry is valid and meaningful"""
    if not isinstance(service, str):
        return False
    
    # Skip if too short
    if len(service.strip()) < 10:
        return False
    
    # Skip HTML-heavy content
    if service.count('<') > 2 or service.count('>') > 2:
        return False
    
    # Skip navigation elements
    nav_keywords = ['header', 'elementor', 'navbar', 'menu', 'login', 'my account']
    if any(keyword in service.lower() for keyword in nav_keywords):
        return False
    
    # Skip generic content
    generic_content = ['home', 'about us', 'contact', 'gallery', 'blog', 'service']
    if service.lower().strip() in generic_content:
        return False
    
    return True

def clean_services(services):
    """Clean and filter services list"""
    if not isinstance(services, list):
        return []
    
    cleaned_services = []
    seen_services = set()
    
    for service in services:
        # Clean HTML content
        cleaned_service = clean_html_content(service)
        
        # Skip if invalid or duplicate
        if not is_valid_service(cleaned_service):
            continue
        
        # Normalize for deduplication
        normalized = cleaned_service.lower().strip()
        if normalized in seen_services:
            continue
        
        seen_services.add(normalized)
        cleaned_services.append(cleaned_service)
    
    return cleaned_services

def clean_packages_treatments(items):
    """Clean packages and treatments data"""
    if not isinstance(items, list):
        return []
    
    cleaned_items = []
    seen_titles = set()
    
    for item in items:
        if not isinstance(item, dict):
            continue
        
        title = clean_html_content(item.get('title', ''))
        content = clean_html_content(item.get('content', ''))
        link = item.get('link', '')
        
        # Skip if title is too generic or empty
        if not title or len(title.strip()) < 5:
            continue
        
        # Skip navigation elements
        nav_keywords = ['header', 'elementor', 'navbar', 'menu']
        if any(keyword in title.lower() for keyword in nav_keywords):
            continue
        
        # Skip duplicates
        normalized_title = title.lower().strip()
        if normalized_title in seen_titles:
            continue
        
        seen_titles.add(normalized_title)
        
        cleaned_items.append({
            'title': title,
            'content': content[:500] if content else '',  # Limit content length
            'link': link
        })
    
    return cleaned_items

def clean_contact_info(contact_info):
    """Clean and structure contact information"""
    if not isinstance(contact_info, dict):
        return {}
    
    cleaned_contact = {}
    
    # Clean phone numbers
    if 'phone' in contact_info:
        phones = contact_info['phone']
        if isinstance(phones, list):
            cleaned_phones = []
            for phone in phones:
                if isinstance(phone, str):
                    # Extract only digits and + symbol
                    cleaned_phone = re.sub(r'[^\d+]', '', phone)
                    if cleaned_phone and len(cleaned_phone) >= 8:
                        cleaned_phones.append(cleaned_phone)
            cleaned_contact['phone'] = list(set(cleaned_phones))
    
    # Clean email addresses
    if 'email' in contact_info:
        emails = contact_info['email']
        if isinstance(emails, list):
            cleaned_emails = []
            for email in emails:
                if isinstance(email, str) and '@' in email:
                    cleaned_emails.append(email.lower().strip())
            cleaned_contact['email'] = list(set(cleaned_emails))
    
    # Clean address
    if 'address' in contact_info:
        addresses = contact_info['address']
        if isinstance(addresses, list):
            cleaned_addresses = []
            for addr in addresses:
                if isinstance(addr, str):
                    # Try to parse JSON address
                    if addr.startswith('{'):
                        try:
                            addr_data = json.loads(addr)
                            # Extract readable address from JSON
                            if isinstance(addr_data, dict):
                                if '@graph' in addr_data:
                                    for item in addr_data['@graph']:
                                        if isinstance(item, dict) and item.get('@type') == 'Place':
                                            if 'address' in item:
                                                addr_obj = item['address']
                                                if isinstance(addr_obj, dict):
                                                    street = addr_obj.get('streetAddress', '')
                                                    city = addr_obj.get('addressLocality', '')
                                                    region = addr_obj.get('addressRegion', '')
                                                    postal = addr_obj.get('postalCode', '')
                                                    country = addr_obj.get('addressCountry', '')
                                                    
                                                    readable_addr = f"{street}, {city}, {region} {postal}, {country}"
                                                    readable_addr = re.sub(r',\s*,', ',', readable_addr).strip(' ,')
                                                    if readable_addr:
                                                        cleaned_addresses.append(readable_addr)
                        except:
                            pass
                    else:
                        # Simple text address
                        cleaned_addr = clean_html_content(addr)
                        if cleaned_addr and len(cleaned_addr) > 5:
                            cleaned_addresses.append(cleaned_addr)
            
            cleaned_contact['address'] = list(set(cleaned_addresses))
    
    return cleaned_contact

def clean_images(images):
    """Clean and validate image URLs"""
    if not isinstance(images, list):
        return []
    
    cleaned_images = []
    seen_urls = set()
    
    for img in images:
        if not isinstance(img, str):
            continue
        
        # Clean URL
        cleaned_url = img.strip()
        if not cleaned_url:
            continue
        
        # Validate URL format
        try:
            parsed = urlparse(cleaned_url)
            if parsed.scheme and parsed.netloc:
                # Normalize URL for deduplication
                normalized_url = cleaned_url.lower()
                if normalized_url not in seen_urls:
                    seen_urls.add(normalized_url)
                    cleaned_images.append(cleaned_url)
        except:
            continue
    
    return cleaned_images

def clean_logos(logos):
    """Clean and validate logo URLs"""
    if not isinstance(logos, list):
        return []
    
    cleaned_logos = []
    seen_urls = set()
    
    for logo in logos:
        if not isinstance(logo, str):
            continue
        
        # Clean URL
        cleaned_url = logo.strip()
        if not cleaned_url:
            continue
        
        # Validate URL format
        try:
            parsed = urlparse(cleaned_url)
            if parsed.scheme and parsed.netloc:
                # Normalize URL for deduplication
                normalized_url = cleaned_url.lower()
                if normalized_url not in seen_urls:
                    seen_urls.add(normalized_url)
                    cleaned_logos.append(cleaned_url)
        except:
            continue
    
    return cleaned_logos

def clean_pricing(pricing):
    """Clean and validate pricing data"""
    if not isinstance(pricing, list):
        return []
    
    cleaned_pricing = []
    seen_prices = set()
    
    for price in pricing:
        if not isinstance(price, str):
            continue
        
        # Clean price string
        cleaned_price = price.strip()
        if not cleaned_price:
            continue
        
        # Extract price patterns (Rs. 1000, $50, etc.)
        price_patterns = [
            r'Rs\.?\s*(\d+(?:,\d+)*)',  # Rs. 1000
            r'\$\s*(\d+(?:,\d+)*)',     # $50
            r'(\d+(?:,\d+)*)\s*Rs',     # 1000 Rs
            r'(\d+(?:,\d+)*)\s*\$',     # 50 $
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, cleaned_price, re.IGNORECASE)
            for match in matches:
                normalized_price = match.lower()
                if normalized_price not in seen_prices:
                    seen_prices.add(normalized_price)
                    cleaned_pricing.append(cleaned_price)
                break
    
    return cleaned_pricing

def clean_wellness_center(center):
    """Clean a single wellness center entry"""
    if not isinstance(center, dict):
        return None
    
    cleaned_center = {
        'id': center.get('id', ''),
        'name': clean_html_content(center.get('name', '')),
        'type': center.get('type', ''),
        'category': center.get('category', ''),
        'location': clean_html_content(center.get('location', '')),
        'url': center.get('url', ''),
        'contact_info': clean_contact_info(center.get('contact_info', {})),
        'services': clean_services(center.get('services', [])),
        'packages': clean_packages_treatments(center.get('packages', [])),
        'treatments': clean_packages_treatments(center.get('treatments', [])),
        'testimonials': clean_packages_treatments(center.get('testimonials', [])),
        'pricing': clean_pricing(center.get('pricing', [])),
        'images': clean_images(center.get('images', [])),
        'logos': clean_logos(center.get('logos', [])),
        'service_categories': center.get('service_categories', {}),
        'pricing_insights': center.get('pricing_insights', {}),
        'data_sources': center.get('data_sources', []),
        'last_updated': center.get('last_updated', '')
    }
    
    # Clean detailed analysis if present
    if 'detailed_analysis' in center:
        detailed = center['detailed_analysis']
        if isinstance(detailed, dict):
            cleaned_center['detailed_analysis'] = {
                'services': clean_services(detailed.get('services', [])),
                'pricing': clean_pricing(detailed.get('pricing', [])),
                'testimonials': clean_packages_treatments(detailed.get('testimonials', [])),
                'images': clean_images(detailed.get('images', [])),
                'logos': clean_logos(detailed.get('logos', [])),
                'contact_info': clean_contact_info(detailed.get('contact_info', {}))
            }
    
    # Clean consolidated data if present
    if 'consolidated_data' in center:
        consolidated = center['consolidated_data']
        if isinstance(consolidated, dict):
            cleaned_center['consolidated_data'] = {
                'services': clean_services(consolidated.get('services', [])),
                'packages': clean_packages_treatments(consolidated.get('packages', [])),
                'treatments': clean_packages_treatments(consolidated.get('treatments', [])),
                'testimonials': clean_packages_treatments(consolidated.get('testimonials', [])),
                'pricing': clean_pricing(consolidated.get('pricing', [])),
                'images': clean_images(consolidated.get('images', [])),
                'logos': clean_logos(consolidated.get('logos', [])),
                'contact_info': clean_contact_info(consolidated.get('contact_info', {})),
                'consolidated_at': consolidated.get('consolidated_at', '')
            }
    
    # Clean WordPress data if present
    if 'wordpress_data' in center:
        wordpress = center['wordpress_data']
        if isinstance(wordpress, dict):
            cleaned_center['wordpress_data'] = {
                'posts': clean_packages_treatments(wordpress.get('posts', [])),
                'pages': clean_packages_treatments(wordpress.get('pages', [])),
                'media': clean_images(wordpress.get('media', [])),
                'categories': wordpress.get('categories', []),
                'tags': wordpress.get('tags', []),
                'logos': clean_logos(wordpress.get('logos', []))
            }
    
    return cleaned_center

def clean_master_dataset(input_file, output_file):
    """Clean the entire master dataset"""
    logger.info(f"Loading dataset from {input_file}")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        logger.error(f"Error loading dataset: {e}")
        return False
    
    logger.info("Starting data cleaning process...")
    
    # Clean metadata
    cleaned_data = {
        'metadata': {
            'created_at': data.get('metadata', {}).get('created_at', ''),
            'version': '2.1',
            'description': 'Cleaned master unified dataset combining all wellness data sources',
            'data_sources': data.get('metadata', {}).get('data_sources', []),
            'cleaned_at': '2025-07-12T01:30:00.000000'
        },
        'wellness_centers': []
    }
    
    # Clean each wellness center
    centers = data.get('wellness_centers', [])
    logger.info(f"Cleaning {len(centers)} wellness centers...")
    
    for i, center in enumerate(centers):
        logger.info(f"Cleaning center {i+1}/{len(centers)}: {center.get('name', 'Unknown')}")
        cleaned_center = clean_wellness_center(center)
        if cleaned_center:
            cleaned_data['wellness_centers'].append(cleaned_center)
    
    # Calculate statistics
    total_centers = len(cleaned_data['wellness_centers'])
    total_services = sum(len(center.get('services', [])) for center in cleaned_data['wellness_centers'])
    total_packages = sum(len(center.get('packages', [])) for center in cleaned_data['wellness_centers'])
    total_treatments = sum(len(center.get('treatments', [])) for center in cleaned_data['wellness_centers'])
    total_pricing = sum(len(center.get('pricing', [])) for center in cleaned_data['wellness_centers'])
    total_images = sum(len(center.get('images', [])) for center in cleaned_data['wellness_centers'])
    total_logos = sum(len(center.get('logos', [])) for center in cleaned_data['wellness_centers'])
    
    # Add summary statistics
    cleaned_data['summary'] = {
        'total_centers': total_centers,
        'total_services': total_services,
        'total_packages': total_packages,
        'total_treatments': total_treatments,
        'total_pricing_items': total_pricing,
        'total_images': total_images,
        'total_logos': total_logos,
        'data_quality': {
            'centers_with_services': sum(1 for c in cleaned_data['wellness_centers'] if c.get('services')),
            'centers_with_pricing': sum(1 for c in cleaned_data['wellness_centers'] if c.get('pricing')),
            'centers_with_images': sum(1 for c in cleaned_data['wellness_centers'] if c.get('images')),
            'centers_with_logos': sum(1 for c in cleaned_data['wellness_centers'] if c.get('logos')),
            'centers_with_contact': sum(1 for c in cleaned_data['wellness_centers'] if c.get('contact_info', {}).get('phone') or c.get('contact_info', {}).get('email'))
        }
    }
    
    # Save cleaned dataset
    logger.info(f"Saving cleaned dataset to {output_file}")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, indent=2, ensure_ascii=False)
        
        logger.info("Data cleaning completed successfully!")
        logger.info(f"Summary: {total_centers} centers, {total_services} services, {total_pricing} pricing items, {total_logos} logos")
        return True
        
    except Exception as e:
        logger.error(f"Error saving cleaned dataset: {e}")
        return False

if __name__ == "__main__":
    input_file = "data/analysis/master_unified_wellness_dataset.json"
    output_file = "data/analysis/cleaned_master_unified_wellness_dataset.json"
    
    success = clean_master_dataset(input_file, output_file)
    if success:
        print(f"✅ Data cleaning completed! Cleaned dataset saved to: {output_file}")
    else:
        print("❌ Data cleaning failed!") 