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

def analyze_network_requests(url, name):
    """Analyze network requests and potential API endpoints"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        logger.info(f"Analyzing network requests for {name} at {url}")
        
        # Get main page
        response = requests.get(url, timeout=15, headers=headers)
        if response.status_code != 200:
            return {'error': f'Failed to load page: {response.status_code}'}
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        analysis = {
            'name': name,
            'url': url,
            'potential_apis': [],
            'ajax_endpoints': [],
            'data_urls': [],
            'script_sources': [],
            'form_actions': [],
            'network_patterns': []
        }
        
        # Find all scripts and analyze for API calls
        scripts = soup.find_all('script')
        for script in scripts:
            if script.string:
                script_content = script.string
                
                # Look for fetch, axios, jQuery.ajax calls
                fetch_patterns = [
                    r'fetch\(["\']([^"\']+)["\']',
                    r'axios\.(get|post)\(["\']([^"\']+)["\']',
                    r'\$\.ajax\(\{[^}]*url:\s*["\']([^"\']+)["\']',
                    r'\.get\(["\']([^"\']+)["\']',
                    r'\.post\(["\']([^"\']+)["\']'
                ]
                
                for pattern in fetch_patterns:
                    matches = re.findall(pattern, script_content)
                    for match in matches:
                        if isinstance(match, tuple):
                            match = match[0] if match[0] else match[1]
                        if match and not match.startswith('#'):
                            full_url = urljoin(url, match)
                            analysis['ajax_endpoints'].append(full_url)
                
                # Look for data URLs in JavaScript
                data_patterns = [
                    r'["\'](/api/[^"\']+)["\']',
                    r'["\'](/ajax/[^"\']+)["\']',
                    r'["\'](/data/[^"\']+)["\']',
                    r'["\'](/services[^"\']*)["\']',
                    r'["\'](/pricing[^"\']*)["\']',
                    r'["\'](/packages[^"\']*)["\']',
                    r'["\'](/treatments[^"\']*)["\']'
                ]
                
                for pattern in data_patterns:
                    matches = re.findall(pattern, script_content)
                    for match in matches:
                        full_url = urljoin(url, match)
                        analysis['data_urls'].append(full_url)
        
        # Find forms and their actions
        forms = soup.find_all('form')
        for form in forms:
            action = form.get('action', '')
            if action:
                full_url = urljoin(url, action)
                analysis['form_actions'].append({
                    'url': full_url,
                    'method': form.get('method', 'GET'),
                    'inputs': [input_tag.get('name', '') for input_tag in form.find_all('input')]
                })
        
        # Look for script sources that might contain data
        script_srcs = soup.find_all('script', src=True)
        for script in script_srcs:
            src = script.get('src', '')
            if src:
                full_url = urljoin(url, src)
                analysis['script_sources'].append(full_url)
        
        # Test potential API endpoints
        potential_endpoints = [
            '/api/services',
            '/api/pricing',
            '/api/packages',
            '/api/treatments',
            '/ajax/services',
            '/ajax/pricing',
            '/data/services.json',
            '/data/pricing.json',
            '/wp-json/wp/v2/posts',
            '/wp-json/wp/v2/pages'
        ]
        
        for endpoint in potential_endpoints:
            test_url = urljoin(url, endpoint)
            try:
                test_response = requests.get(test_url, timeout=5, headers=headers)
                if test_response.status_code == 200:
                    content_type = test_response.headers.get('content-type', '')
                    if 'json' in content_type or 'application' in content_type:
                        analysis['potential_apis'].append({
                            'url': test_url,
                            'status': test_response.status_code,
                            'content_type': content_type,
                            'content_preview': test_response.text[:200] + '...' if len(test_response.text) > 200 else test_response.text
                        })
            except:
                pass
        
        # Look for network patterns in the HTML
        text_content = soup.get_text()
        
        # Common patterns that indicate dynamic data loading
        network_patterns = [
            'ajax',
            'fetch',
            'xmlhttprequest',
            'axios',
            'jquery.ajax',
            'api',
            'endpoint',
            'json',
            'xml'
        ]
        
        for pattern in network_patterns:
            if pattern in text_content.lower():
                analysis['network_patterns'].append(pattern)
        
        return analysis
        
    except Exception as e:
        logger.error(f"Error analyzing network for {name}: {str(e)}")
        return {'error': str(e), 'name': name}

def test_api_endpoints(url, endpoints):
    """Test specific API endpoints for data"""
    results = []
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'application/json, text/plain, */*'
    }
    
    for endpoint in endpoints:
        test_url = urljoin(url, endpoint)
        try:
            response = requests.get(test_url, timeout=10, headers=headers)
            if response.status_code == 200:
                try:
                    data = response.json()
                    results.append({
                        'endpoint': endpoint,
                        'url': test_url,
                        'data': data
                    })
                except:
                    results.append({
                        'endpoint': endpoint,
                        'url': test_url,
                        'data': response.text[:500] + '...' if len(response.text) > 500 else response.text
                    })
        except Exception as e:
            results.append({
                'endpoint': endpoint,
                'url': test_url,
                'error': str(e)
            })
    
    return results

def main():
    """Analyze network requests for all resorts"""
    # Load resorts list
    with open('data/resorts_list.json', 'r') as f:
        resorts = json.load(f)
    
    print("Starting network analysis...")
    
    for resort in resorts:
        print(f"\nAnalyzing network for {resort['name']}...")
        analysis = analyze_network_requests(resort['url'], resort['name'])
        
        # Save analysis
        filename = f'data/network_analysis_{resort["name"].replace(" ", "_").replace("&", "and").lower()}.json'
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        
        print(f"Network analysis saved to {filename}")
        
        # Print key findings
        if 'error' not in analysis:
            print(f"  AJAX endpoints: {len(analysis['ajax_endpoints'])}")
            print(f"  Data URLs: {len(analysis['data_urls'])}")
            print(f"  Potential APIs: {len(analysis['potential_apis'])}")
            print(f"  Form actions: {len(analysis['form_actions'])}")
            print(f"  Network patterns: {len(analysis['network_patterns'])}")
        
        time.sleep(1)  # Be respectful

if __name__ == '__main__':
    main() 