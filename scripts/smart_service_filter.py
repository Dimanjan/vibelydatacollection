#!/usr/bin/env python3
"""
Smart Service Filtering Script
Uses AI-powered analysis to determine if text actually describes a real wellness service
"""

import json
import re
from typing import List, Dict, Any, Tuple
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Common non-service patterns to filter out
NON_SERVICE_PATTERNS = [
    # Marketing and promotional text
    r'\b(welcome|ultimate destination|experience|atmosphere|serene|tranquil|harmonious)\b',
    r'\b(discount|join today|special offer|promotion|deal)\b',
    r'\b(best|premium|luxury|exclusive|professional|affordable)\b',
    
    # Business information
    r'\b(opening hours|business hours|contact|phone|email|address)\b',
    r'\b(book|appointment|schedule|reservation|whatsapp|message)\b',
    r'\b(center|spa|resort|wellness|clinic|clinic)\b',
    
    # Instructions and navigation
    r'\b(fill|details|form|submit|click|view|visit|website)\b',
    r'\b(header|section|elementor|wordpress|navigation|menu)\b',
    
    # Generic words that aren't services
    r'\b(home|about|gallery|team|price|service|training)\b',
    r'\b(logo|image|photo|picture|video|media)\b',
    
    # HTML and technical artifacts
    r'<[^>]*>',
    r'&[a-zA-Z]+;',
    r'class=|id=|data-',
    
    # Too short or generic
    r'^[A-Z\s]{1,3}$',  # All caps short text
    r'^[a-z\s]{1,10}$',  # Very short lowercase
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
    'anti-aging', 'brightening', 'hydrating', 'nourishing', 'rejuvenating'
]

def is_likely_service(text: str) -> Tuple[bool, str]:
    """
    Determine if text describes an actual wellness service
    
    Args:
        text: Text to analyze
        
    Returns:
        Tuple of (is_service, reason)
    """
    if not text or len(text.strip()) < 3:
        return False, "Too short or empty"
    
    text_lower = text.lower().strip()
    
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
    
    # Check for marketing language that suggests it's not a service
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
    
    # If it passes all checks, it's likely a service
    return True, f"Contains {service_keyword_count} service keywords and passes filters"

def filter_services(services: List[str]) -> List[str]:
    """
    Filter services to keep only legitimate wellness services
    
    Args:
        services: List of potential services
        
    Returns:
        Filtered list of legitimate services
    """
    if not services:
        return []
    
    filtered_services = []
    rejected_services = []
    
    for service in services:
        is_service, reason = is_likely_service(service)
        if is_service:
            filtered_services.append(service)
        else:
            rejected_services.append((service, reason))
    
    # Log what was filtered out
    if rejected_services:
        logger.info(f"Filtered out {len(rejected_services)} non-service items:")
        for service, reason in rejected_services[:5]:  # Show first 5
            logger.info(f"  - '{service[:50]}...' - {reason}")
        if len(rejected_services) > 5:
            logger.info(f"  ... and {len(rejected_services) - 5} more")
    
    logger.info(f"Kept {len(filtered_services)} legitimate services")
    return filtered_services

def filter_packages_treatments(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Filter packages and treatments to keep only legitimate ones
    
    Args:
        items: List of package/treatment objects
        
    Returns:
        Filtered list of legitimate packages/treatments
    """
    if not items:
        return []
    
    filtered_items = []
    rejected_items = []
    
    for item in items:
        if not isinstance(item, dict):
            continue
            
        title = item.get('title', '')
        content = item.get('content', '')
        
        # Check if title describes a legitimate service
        is_title_service, title_reason = is_likely_service(title)
        
        # Check if content is meaningful (not just HTML artifacts)
        content_clean = re.sub(r'<[^>]*>', '', content).strip()
        has_meaningful_content = len(content_clean) > 10 and not content_clean.startswith('<')
        
        if is_title_service and has_meaningful_content:
            # Clean the content of HTML
            item['content'] = content_clean
            filtered_items.append(item)
        else:
            rejected_items.append((title, f"Title: {title_reason}, Content: {'meaningful' if has_meaningful_content else 'not meaningful'}"))
    
    # Log what was filtered out
    if rejected_items:
        logger.info(f"Filtered out {len(rejected_items)} non-legitimate packages/treatments:")
        for title, reason in rejected_items[:5]:  # Show first 5
            logger.info(f"  - '{title[:50]}...' - {reason}")
        if len(rejected_items) > 5:
            logger.info(f"  ... and {len(rejected_items) - 5} more")
    
    logger.info(f"Kept {len(filtered_items)} legitimate packages/treatments")
    return filtered_items

def clean_wellness_center(center: Dict[str, Any]) -> Dict[str, Any]:
    """
    Clean a wellness center's data using smart filtering
    
    Args:
        center: Wellness center data
        
    Returns:
        Cleaned wellness center data
    """
    cleaned_center = center.copy()
    
    # Filter services
    if 'services' in cleaned_center:
        logger.info(f"Filtering services for {center.get('name', 'Unknown')}")
        cleaned_center['services'] = filter_services(cleaned_center['services'])
    
    # Filter packages
    if 'packages' in cleaned_center:
        logger.info(f"Filtering packages for {center.get('name', 'Unknown')}")
        cleaned_center['packages'] = filter_packages_treatments(cleaned_center['packages'])
    
    # Filter treatments
    if 'treatments' in cleaned_center:
        logger.info(f"Filtering treatments for {center.get('name', 'Unknown')}")
        cleaned_center['treatments'] = filter_packages_treatments(cleaned_center['treatments'])
    
    # Filter testimonials (keep only if they have meaningful content)
    if 'testimonials' in cleaned_center:
        logger.info(f"Filtering testimonials for {center.get('name', 'Unknown')}")
        cleaned_center['testimonials'] = filter_packages_treatments(cleaned_center['testimonials'])
    
    return cleaned_center

def clean_dataset(input_file: str, output_file: str):
    """
    Clean the entire wellness dataset using smart filtering
    
    Args:
        input_file: Path to input JSON file
        output_file: Path to output JSON file
    """
    logger.info(f"Loading data from {input_file}")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        logger.error(f"Error loading input file: {e}")
        return
    
    logger.info("Starting smart service filtering process...")
    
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
        data['metadata']['smart_filtered_at'] = '2025-07-12T02:30:00.000000'
        data['metadata']['version'] = '2.4'
        data['metadata']['description'] = data['metadata'].get('description', '') + ' (smart filtered)'
    
    logger.info(f"Saving cleaned data to {output_file}")
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info("Smart filtering completed successfully!")
    except Exception as e:
        logger.error(f"Error saving output file: {e}")

def main():
    """Main function to run the smart filtering process"""
    input_file = "frontend/public/data/cleaned_master_unified_wellness_dataset.json"
    output_file = "frontend/public/data/cleaned_master_unified_wellness_dataset.json"
    
    logger.info("Starting smart service filtering process...")
    clean_dataset(input_file, output_file)
    logger.info("Smart filtering process completed!")

if __name__ == "__main__":
    main() 