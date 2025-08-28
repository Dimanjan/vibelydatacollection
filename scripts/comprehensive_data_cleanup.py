#!/usr/bin/env python3
"""
Comprehensive Data Cleanup Script
Fixes all data quality issues identified in the frontend
"""

import json
import re
import html
from bs4 import BeautifulSoup
from typing import Any, Dict, List, Tuple
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Patterns to identify non-service content
NON_SERVICE_PATTERNS = [
    # Marketing and promotional
    r'\b(welcome|ultimate destination|experience|atmosphere|serene|tranquil|harmonious)\b',
    r'\b(discount|join today|special offer|promotion|deal)\b',
    r'\b(best|premium|luxury|exclusive|professional|affordable)\b',
    
    # Business info
    r'\b(opening hours|business hours|contact|phone|email|address)\b',
    r'\b(book|appointment|schedule|reservation|whatsapp|message)\b',
    r'\b(center|spa|resort|wellness|clinic)\b',
    
    # Navigation and UI
    r'\b(fill|details|form|submit|click|view|visit|website)\b',
    r'\b(header|section|elementor|wordpress|navigation|menu)\b',
    r'\b(home|about|gallery|team|price|service|training)\b',
    r'\b(logo|image|photo|picture|video|media)\b',
    
    # Technical artifacts
    r'<[^>]*>',
    r'&[a-zA-Z]+;',
    r'class=|id=|data-',
    r'var\s+\w+\s*=',
    r'function\s*\(',
    r'console\.log',
    r'validationMessages',
    
    # Too short or generic
    r'^[A-Z\s]{1,3}$',
    r'^[a-z\s]{1,10}$',
]

# Blog/article indicators
BLOG_INDICATORS = [
    'blog', 'article', 'post', 'news', 'update', 'guide', 'tips',
    'how to', 'what is', 'complete guide', 'comprehensive guide',
    'international day', 'celebrating', 'annual', 'anniversary',
    'testimonial', 'review', 'feedback', 'experience',
    'dr.', 'doctor', 'author', 'written by', 'published',
    'as the world', 'in this article', 'in this guide',
    'join us as we', 'let us explore', 'discover how',
    'this is a', 'this article', 'this guide', 'this post'
]

# Legitimate wellness service keywords
WELLNESS_SERVICE_KEYWORDS = [
    'massage', 'therapy', 'treatment', 'session', 'package', 'combo',
    'facial', 'body', 'care', 'beauty', 'relaxation', 'wellness',
    'spa', 'therapy', 'healing', 'rejuvenation', 'detox', 'cleansing',
    'yoga', 'meditation', 'aromatherapy', 'reflexology', 'acupressure',
    'shiatsu', 'thai', 'swedish', 'deep tissue', 'hot stone', 'couples',
    'facial', 'manicure', 'pedicure', 'waxing', 'threading', 'hair',
    'skin', 'body wrap', 'scrub', 'exfoliation', 'moisturizing',
    'anti-aging', 'brightening', 'hydrating', 'nourishing', 'rejuvenating',
    'ayurvedic', 'panchakarma', 'shirodhara', 'abhyanga', 'udvartana'
]

def clean_html_text(text: str) -> str:
    """Clean HTML text by removing tags and decoding entities"""
    if not text or not isinstance(text, str):
        return ""
    
    # Decode HTML entities first
    text = html.unescape(text)
    
    # Remove all HTML tags using BeautifulSoup
    soup = BeautifulSoup(text, 'html.parser')
    text = soup.get_text(separator=' ', strip=True)
    
    # Clean up extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text

def is_javascript_code(text: str) -> bool:
    """Check if text contains JavaScript code"""
    if not text:
        return False
    
    js_patterns = [
        r'var\s+\w+\s*=',
        r'function\s*\(',
        r'console\.log',
        r'validationMessages',
        r'required:\s*"',
        r'email:\s*"',
        r'url:\s*"',
        r'date:\s*"',
        r'\{[^}]*required[^}]*\}',
        r'\{[^}]*email[^}]*\}',
    ]
    
    for pattern in js_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    
    return False

def is_blog_or_article(text: str) -> bool:
    """Check if text is a blog post or article"""
    if not text:
        return False
    
    text_lower = text.lower()
    
    # Check for blog indicators
    for indicator in BLOG_INDICATORS:
        if indicator in text_lower:
            return True
    
    # Check for article-like patterns
    if re.search(r'[A-Z][a-z]+\s+\d{4}', text):  # Month Year pattern
        return True
    
    if re.search(r'dr\.\s+[A-Z]', text):  # Doctor name pattern
        return True
    
    if len(text) > 200 and any(word in text_lower for word in ['article', 'guide', 'post', 'blog']):
        return True
    
    return False

def is_likely_service(text: str) -> Tuple[bool, str]:
    """Determine if text describes an actual wellness service"""
    if not text or len(text.strip()) < 3:
        return False, "Too short or empty"
    
    # Clean HTML first
    text = clean_html_text(text)
    if not text:
        return False, "Empty after HTML cleaning"
    
    text_lower = text.lower().strip()
    
    # Check for JavaScript code
    if is_javascript_code(text):
        return False, "Contains JavaScript code"
    
    # Check for blog/article content
    if is_blog_or_article(text):
        return False, "Appears to be blog/article content"
    
    # Check for non-service patterns
    for pattern in NON_SERVICE_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return False, f"Matches non-service pattern: {pattern}"
    
    # Check if it contains legitimate service keywords
    service_keyword_count = 0
    for keyword in WELLNESS_SERVICE_KEYWORDS:
        if keyword in text_lower:
            service_keyword_count += 1
    
    # Must have at least one service keyword
    if service_keyword_count == 0:
        return False, "No service keywords found"
    
    # Check for marketing language
    marketing_indicators = [
        'welcome to', 'ultimate destination', 'experience', 'atmosphere',
        'book your', 'contact us', 'visit our', 'call us', 'email us',
        'opening hours', 'business hours', 'get discount', 'join today',
        'special offer', 'limited time', 'exclusive', 'premium'
    ]
    
    for indicator in marketing_indicators:
        if indicator in text_lower:
            return False, f"Contains marketing language: {indicator}"
    
    # Check if it's just a business name or location
    if len(text.split()) <= 3 and any(word in text_lower for word in ['spa', 'center', 'resort', 'clinic', 'wellness']):
        if not any(keyword in text_lower for keyword in ['massage', 'therapy', 'treatment', 'session']):
            return False, "Appears to be business name/location, not service"
    
    # Check if it's instructions or navigation
    instruction_indicators = [
        'book', 'appointment', 'schedule', 'reservation', 'whatsapp',
        'message', 'fill', 'details', 'form', 'submit', 'click', 'view'
    ]
    
    if any(indicator in text_lower for indicator in instruction_indicators):
        return False, "Appears to be instructions/navigation"
    
    return True, f"Contains {service_keyword_count} service keywords and passes filters"

def clean_contact_info(contact_info: Dict[str, Any]) -> Dict[str, Any]:
    """Clean contact information, removing JavaScript and invalid data"""
    if not isinstance(contact_info, dict):
        return {}
    
    cleaned_contact = {}
    
    for key, value in contact_info.items():
        if isinstance(value, list):
            cleaned_values = []
            for item in value:
                cleaned_item = clean_html_text(str(item))
                # Remove JavaScript code and invalid addresses
                if cleaned_item and not is_javascript_code(cleaned_item):
                    if key == 'address':
                        # Additional address validation
                        if len(cleaned_item) > 10 and not any(word in cleaned_item.lower() for word in ['validation', 'required', 'email', 'url', 'date']):
                            cleaned_values.append(cleaned_item)
                    else:
                        cleaned_values.append(cleaned_item)
            cleaned_contact[key] = cleaned_values
        elif isinstance(value, str):
            cleaned_value = clean_html_text(value)
            if cleaned_value and not is_javascript_code(cleaned_value):
                cleaned_contact[key] = cleaned_value
    
    return cleaned_contact

def clean_and_filter_services(services: List[str]) -> List[str]:
    """Clean and filter services to keep only legitimate wellness services"""
    if not services:
        return []
    
    filtered_services = []
    rejected_services = []
    
    for service in services:
        # First clean HTML
        cleaned_service = clean_html_text(service)
        
        # Then check if it's a legitimate service
        is_service, reason = is_likely_service(cleaned_service)
        
        if is_service and cleaned_service:
            filtered_services.append(cleaned_service)
        else:
            rejected_services.append((service, reason))
    
    # Log what was filtered out
    if rejected_services:
        logger.info(f"Filtered out {len(rejected_services)} non-service items:")
        for service, reason in rejected_services[:5]:
            logger.info(f"  - '{service[:50]}...' - {reason}")
        if len(rejected_services) > 5:
            logger.info(f"  ... and {len(rejected_services) - 5} more")
    
    logger.info(f"Kept {len(filtered_services)} legitimate services")
    return filtered_services

def clean_and_filter_packages_treatments(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Clean and filter packages and treatments, removing blogs/articles"""
    if not items:
        return []
    
    filtered_items = []
    rejected_items = []
    
    for item in items:
        if not isinstance(item, dict):
            continue
            
        title = clean_html_text(item.get('title', ''))
        content = clean_html_text(item.get('content', ''))
        
        # Skip if it's a blog or article
        if is_blog_or_article(title) or is_blog_or_article(content):
            rejected_items.append((title, "Blog/article content"))
            continue
        
        # Check if title describes a legitimate service
        is_title_service, title_reason = is_likely_service(title)
        
        # Check if content is meaningful and not a blog
        has_meaningful_content = len(content) > 10 and not is_blog_or_article(content)
        
        if is_title_service and has_meaningful_content:
            filtered_items.append({
                'title': title,
                'content': content,
                'link': item.get('link', '')
            })
        else:
            rejected_items.append((title, f"Title: {title_reason}, Content: {'meaningful' if has_meaningful_content else 'not meaningful'}"))
    
    # Log what was filtered out
    if rejected_items:
        logger.info(f"Filtered out {len(rejected_items)} non-legitimate packages/treatments:")
        for title, reason in rejected_items[:5]:
            logger.info(f"  - '{title[:50]}...' - {reason}")
        if len(rejected_items) > 5:
            logger.info(f"  ... and {len(rejected_items) - 5} more")
    
    logger.info(f"Kept {len(filtered_items)} legitimate packages/treatments")
    return filtered_items

def recursive_clean(obj):
    """Recursively clean all strings in the data structure"""
    if isinstance(obj, str):
        return clean_html_text(obj)
    elif isinstance(obj, list):
        return [recursive_clean(item) for item in obj]
    elif isinstance(obj, dict):
        return {k: recursive_clean(v) for k, v in obj.items()}
    else:
        return obj

def clean_wellness_center(center: Dict[str, Any]) -> Dict[str, Any]:
    """Clean a wellness center's data comprehensively"""
    cleaned_center = center.copy()
    
    # Clean contact info first
    if 'contact_info' in cleaned_center:
        logger.info(f"Cleaning contact info for {center.get('name', 'Unknown')}")
        cleaned_center['contact_info'] = clean_contact_info(cleaned_center['contact_info'])
    
    # Clean and filter services
    if 'services' in cleaned_center:
        logger.info(f"Cleaning and filtering services for {center.get('name', 'Unknown')}")
        cleaned_center['services'] = clean_and_filter_services(cleaned_center['services'])
    
    # Clean and filter packages
    if 'packages' in cleaned_center:
        logger.info(f"Cleaning and filtering packages for {center.get('name', 'Unknown')}")
        cleaned_center['packages'] = clean_and_filter_packages_treatments(cleaned_center['packages'])
    
    # Clean and filter treatments
    if 'treatments' in cleaned_center:
        logger.info(f"Cleaning and filtering treatments for {center.get('name', 'Unknown')}")
        cleaned_center['treatments'] = clean_and_filter_packages_treatments(cleaned_center['treatments'])
    
    # Clean and filter testimonials
    if 'testimonials' in cleaned_center:
        logger.info(f"Cleaning and filtering testimonials for {center.get('name', 'Unknown')}")
        cleaned_center['testimonials'] = clean_and_filter_packages_treatments(cleaned_center['testimonials'])
    
    # Recursively clean all other fields
    for key in ['detailed_analysis', 'consolidated_data', 'service_categories']:
        if key in cleaned_center:
            cleaned_center[key] = recursive_clean(cleaned_center[key])
    
    return cleaned_center

def clean_dataset(input_file: str, output_file: str):
    """Clean the entire wellness dataset comprehensively"""
    logger.info(f"Loading data from {input_file}")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        logger.error(f"Error loading input file: {e}")
        return
    
    logger.info("Starting comprehensive data cleanup process...")
    
    # Clean wellness centers
    if 'wellness_centers' in data:
        cleaned_centers = []
        total_centers = len(data['wellness_centers'])
        
        for i, center in enumerate(data['wellness_centers'], 1):
            logger.info(f"Cleaning center {i}/{total_centers}: {center.get('name', 'Unknown')}")
            cleaned_center = clean_wellness_center(center)
            cleaned_centers.append(cleaned_center)
        
        data['wellness_centers'] = cleaned_centers
    
    # Update metadata
    if 'metadata' in data:
        data['metadata']['comprehensive_cleaned_at'] = '2025-07-12T03:00:00.000000'
        data['metadata']['version'] = '3.0'
        data['metadata']['description'] = data['metadata'].get('description', '') + ' (comprehensive cleanup)'
    
    logger.info(f"Saving cleaned data to {output_file}")
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info("Comprehensive cleanup completed successfully!")
    except Exception as e:
        logger.error(f"Error saving output file: {e}")

def main():
    """Main function to run the comprehensive cleanup process"""
    input_file = "frontend/public/data/cleaned_master_unified_wellness_dataset.json"
    output_file = "frontend/public/data/cleaned_master_unified_wellness_dataset.json"
    
    logger.info("Starting comprehensive data cleanup process...")
    clean_dataset(input_file, output_file)
    logger.info("Comprehensive cleanup process completed!")

if __name__ == "__main__":
    main() 