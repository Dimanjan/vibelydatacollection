#!/usr/bin/env python3
"""
HTML Data Cleaning Script for Wellness Dataset
Removes HTML tags and extracts clean text content
"""

import json
import re
import html
from bs4 import BeautifulSoup
from typing import Any, Dict, List, Union
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def clean_html_text(text: str) -> str:
    """
    Clean HTML text by removing tags and decoding entities, even if tags are embedded in a longer string.
    """
    if not text or not isinstance(text, str):
        return ""
    text = html.unescape(text)
    # Remove all HTML tags, even if embedded
    soup = BeautifulSoup(text, 'html.parser')
    text = soup.get_text(separator=' ', strip=True)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def clean_array_data(data: List[Any]) -> List[str]:
    """
    Clean an array of data, handling both strings and objects
    
    Args:
        data: Array of data items
        
    Returns:
        Cleaned array of strings
    """
    if not isinstance(data, list):
        return []
    
    cleaned_items = []
    for item in data:
        if isinstance(item, str):
            cleaned = clean_html_text(item)
            if cleaned:  # Only add non-empty items
                cleaned_items.append(cleaned)
        elif isinstance(item, dict):
            # Handle objects with title/content structure
            if 'title' in item and 'content' in item:
                title = clean_html_text(item.get('title', ''))
                content = clean_html_text(item.get('content', ''))
                if title:
                    cleaned_items.append(title)
                if content and content != title:
                    cleaned_items.append(content)
            elif 'title' in item:
                title = clean_html_text(item.get('title', ''))
                if title:
                    cleaned_items.append(title)
            elif 'content' in item:
                content = clean_html_text(item.get('content', ''))
                if content:
                    cleaned_items.append(content)
    
    return cleaned_items

def clean_array_of_dicts(arr: List[dict], keys_to_clean: List[str]) -> List[dict]:
    """
    Clean specified keys in a list of dicts (e.g., 'title', 'content')
    """
    cleaned = []
    for item in arr:
        if isinstance(item, dict):
            new_item = item.copy()
            for k in keys_to_clean:
                if k in new_item:
                    new_item[k] = clean_html_text(new_item[k])
            cleaned.append(new_item)
    return cleaned

def clean_wellness_center(center: Dict[str, Any]) -> Dict[str, Any]:
    """
    Clean a single wellness center's data
    
    Args:
        center: Wellness center data dictionary
        
    Returns:
        Cleaned wellness center data
    """
    cleaned_center = center.copy()
    
    # Clean services array (all HTML tags from any string)
    if 'services' in cleaned_center:
        cleaned_center['services'] = [clean_html_text(s) for s in cleaned_center['services'] if isinstance(s, str)]
    
    # Clean packages, treatments, testimonials (clean 'title' and 'content')
    for key in ['packages', 'treatments', 'testimonials']:
        if key in cleaned_center:
            cleaned_center[key] = clean_array_of_dicts(cleaned_center[key], ['title', 'content'])
    
    # Clean contact info
    if 'contact_info' in cleaned_center:
        contact_info = cleaned_center['contact_info']
        if isinstance(contact_info, dict):
            for key, value in contact_info.items():
                if isinstance(value, list):
                    contact_info[key] = [clean_html_text(str(item)) for item in value if clean_html_text(str(item))]
                elif isinstance(value, str):
                    contact_info[key] = clean_html_text(value)
    
    # Clean description
    if 'description' in cleaned_center:
        cleaned_center['description'] = clean_html_text(cleaned_center['description'])
    
    # Clean name
    if 'name' in cleaned_center:
        cleaned_center['name'] = clean_html_text(cleaned_center['name'])
    
    return cleaned_center

def recursive_clean(obj):
    """
    Recursively clean all strings in the data structure by stripping HTML tags.
    """
    if isinstance(obj, str):
        return clean_html_text(obj)
    elif isinstance(obj, list):
        return [recursive_clean(item) for item in obj]
    elif isinstance(obj, dict):
        return {k: recursive_clean(v) for k, v in obj.items()}
    else:
        return obj

def clean_dataset(input_file: str, output_file: str):
    """
    Clean the entire wellness dataset
    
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
    
    logger.info("Starting HTML cleaning process...")
    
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
        data['metadata']['html_cleaned_at'] = '2025-07-12T02:00:00.000000'
        data['metadata']['version'] = '2.3'
        data['metadata']['description'] = data['metadata'].get('description', '') + ' (recursive HTML cleaned)'
    
    logger.info(f"Saving cleaned data to {output_file}")
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        logger.info("HTML cleaning completed successfully!")
    except Exception as e:
        logger.error(f"Error saving output file: {e}")

def main():
    """Main function to run the HTML cleaning process"""
    input_file = "frontend/public/data/cleaned_master_unified_wellness_dataset.json"
    output_file = "frontend/public/data/cleaned_master_unified_wellness_dataset.json"
    
    logger.info("Starting HTML data cleaning process...")
    clean_dataset(input_file, output_file)
    logger.info("HTML cleaning process completed!")

if __name__ == "__main__":
    main() 