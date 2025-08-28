#!/usr/bin/env python3
"""
Final HTML Cleanup Script
Removes all remaining HTML tags from the data
"""

import json
import re
import html
from bs4 import BeautifulSoup
from typing import Any, Dict, List
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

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
    
    # Remove any remaining HTML-like patterns
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'&[a-zA-Z]+;', '', text)
    
    return text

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

def clean_dataset(input_file: str, output_file: str):
    """Clean the entire wellness dataset of all HTML"""
    logger.info(f"Loading data from {input_file}")
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        logger.error(f"Error loading input file: {e}")
        return
    
    logger.info("Starting final HTML cleanup process...")
    
    # Recursively clean all data
    cleaned_data = recursive_clean(data)
    
    # Update metadata
    if 'metadata' in cleaned_data:
        cleaned_data['metadata']['final_html_cleaned_at'] = '2025-07-12T03:15:00.000000'
        cleaned_data['metadata']['version'] = '3.1'
        cleaned_data['metadata']['description'] = cleaned_data['metadata'].get('description', '') + ' (final HTML cleanup)'
    
    logger.info(f"Saving cleaned data to {output_file}")
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(cleaned_data, f, indent=2, ensure_ascii=False)
        logger.info("Final HTML cleanup completed successfully!")
    except Exception as e:
        logger.error(f"Error saving output file: {e}")

def main():
    """Main function to run the final HTML cleanup process"""
    input_file = "frontend/public/data/cleaned_master_unified_wellness_dataset.json"
    output_file = "frontend/public/data/cleaned_master_unified_wellness_dataset.json"
    
    logger.info("Starting final HTML cleanup process...")
    clean_dataset(input_file, output_file)
    logger.info("Final HTML cleanup process completed!")

if __name__ == "__main__":
    main() 