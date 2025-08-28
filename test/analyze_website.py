import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urljoin, urlparse
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_website_structure(url, name):
    """Analyze website structure to find data sources"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        logger.info(f"Analyzing {name} at {url}")
        
        # Get main page
        response = requests.get(url, timeout=15, headers=headers)
        if response.status_code != 200:
            return {'error': f'Failed to load page: {response.status_code}'}
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        analysis = {
            'name': name,
            'url': url,
            'page_title': soup.find('title').get_text().strip() if soup.find('title') else 'N/A',
            'meta_description': '',
            'scripts': [],
            'api_endpoints': [],
            'data_sources': [],
            'forms': [],
            'ajax_indicators': [],
            'structured_data': []
        }
        
        # Extract meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            analysis['meta_description'] = meta_desc.get('content', '')
        
        # Find all scripts
        scripts = soup.find_all('script')
        for script in scripts:
            src = script.get('src', '')
            if src:
                analysis['scripts'].append(urljoin(url, src))
            
            # Look for inline scripts with data
            if script.string:
                script_content = script.string
                
                # Look for API endpoints
                api_patterns = [
                    r'["\'](/api/[^"\']+)["\']',
                    r'["\'](/ajax/[^"\']+)["\']',
                    r'["\'](/data/[^"\']+)["\']',
                    r'["\'](/services[^"\']*)["\']',
                    r'["\'](/pricing[^"\']*)["\']'
                ]
                
                for pattern in api_patterns:
                    matches = re.findall(pattern, script_content)
                    analysis['api_endpoints'].extend(matches)
                
                # Look for data objects
                data_patterns = [
                    r'var\s+(\w+)\s*=\s*(\{[^}]+\})',
                    r'const\s+(\w+)\s*=\s*(\{[^}]+\})',
                    r'window\.(\w+)\s*=\s*(\{[^}]+\})'
                ]
                
                for pattern in data_patterns:
                    matches = re.findall(pattern, script_content)
                    for var_name, data in matches:
                        analysis['data_sources'].append({
                            'variable': var_name,
                            'data_preview': data[:200] + '...' if len(data) > 200 else data
                        })
        
        # Find forms (potential data submission points)
        forms = soup.find_all('form')
        for form in forms:
            action = form.get('action', '')
            method = form.get('method', 'GET')
            inputs = [input_tag.get('name', '') for input_tag in form.find_all('input')]
            analysis['forms'].append({
                'action': urljoin(url, action) if action else url,
                'method': method,
                'inputs': inputs
            })
        
        # Look for AJAX indicators
        ajax_indicators = [
            'ajax',
            'fetch',
            'xmlhttprequest',
            'axios',
            'jquery.ajax'
        ]
        
        for indicator in ajax_indicators:
            if indicator in response.text.lower():
                analysis['ajax_indicators'].append(indicator)
        
        # Extract structured data (JSON-LD, microdata)
        structured_scripts = soup.find_all('script', type='application/ld+json')
        for script in structured_scripts:
            try:
                data = json.loads(script.string)
                analysis['structured_data'].append(data)
            except:
                pass
        
        # Look for specific data patterns
        text_content = soup.get_text()
        
        # Services patterns
        service_patterns = [
            r'service[s]?\s*[:=]\s*["\']([^"\']+)["\']',
            r'treatment[s]?\s*[:=]\s*["\']([^"\']+)["\']',
            r'package[s]?\s*[:=]\s*["\']([^"\']+)["\']'
        ]
        
        for pattern in service_patterns:
            matches = re.findall(pattern, text_content, re.IGNORECASE)
            analysis['data_sources'].extend([{'type': 'service', 'value': match} for match in matches])
        
        # Pricing patterns
        pricing_patterns = [
            r'price[s]?\s*[:=]\s*["\']([^"\']+)["\']',
            r'cost[s]?\s*[:=]\s*["\']([^"\']+)["\']',
            r'rate[s]?\s*[:=]\s*["\']([^"\']+)["\']'
        ]
        
        for pattern in pricing_patterns:
            matches = re.findall(pattern, text_content, re.IGNORECASE)
            analysis['data_sources'].extend([{'type': 'pricing', 'value': match} for match in matches])
        
        return analysis
        
    except Exception as e:
        logger.error(f"Error analyzing {name}: {str(e)}")
        return {'error': str(e), 'name': name}

def main():
    """Analyze all resorts in the list"""
    # Load resorts list
    with open('data/resorts_list.json', 'r') as f:
        resorts = json.load(f)
    
    print("Starting website analysis...")
    
    for resort in resorts:
        print(f"\nAnalyzing {resort['name']}...")
        analysis = analyze_website_structure(resort['url'], resort['name'])
        
        # Save analysis
        filename = f'data/analysis_{resort["name"].replace(" ", "_").replace("&", "and").lower()}.json'
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        
        print(f"Analysis saved to {filename}")
        
        # Print key findings
        if 'error' not in analysis:
            print(f"  Scripts found: {len(analysis['scripts'])}")
            print(f"  API endpoints: {len(analysis['api_endpoints'])}")
            print(f"  Forms found: {len(analysis['forms'])}")
            print(f"  Data sources: {len(analysis['data_sources'])}")
            print(f"  Structured data: {len(analysis['structured_data'])}")
        
        time.sleep(1)  # Be respectful

if __name__ == '__main__':
    main() 