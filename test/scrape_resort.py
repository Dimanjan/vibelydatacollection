import requests
from bs4 import BeautifulSoup
import json
import os
import time

# Function to scrape a single resort
def scrape_resort(url, name):
    try:
        response = requests.get(url, timeout=10)
        if response.status_code != 200:
            return {'error': f'Failed to load page: {response.status_code}', 'name': name}
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title = soup.find('title').text.strip() if soup.find('title') else 'N/A'
        # Generic extraction: find all h2/h3 for services, p for potential pricing
        services = [h.text.strip() for h in soup.find_all(['h2', 'h3'])]
        pricing = [p.text.strip() for p in soup.find_all('p') if 'Rs.' in p.text or '$' in p.text]
        
        data = {
            'name': name,
            'title': title,
            'services': services[:10],  # Limit for brevity
            'pricing': pricing[:5]
        }
        return data
    except Exception as e:
        return {'error': str(e), 'name': name}

# Run and save to data folder
if __name__ == '__main__':
    with open('data/resorts_list.json', 'r') as f:
        resorts = json.load(f)
    
    for resort in resorts:
        print(f"Scraping {resort['name']}...")
        data = scrape_resort(resort['url'], resort['name'])
        filename = f'data/{resort["name"].replace(" ", "_").lower()}.json'
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
        print(f'Data scraped and saved to {filename}')
        time.sleep(1)  # Be nice to servers 