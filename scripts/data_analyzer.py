import json
import re
from collections import Counter
from datetime import datetime

def analyze_wellness_data():
    """Analyze the comprehensive wellness data collected"""
    
    try:
        # Load master consolidated data
        with open('data/master_consolidated_data.json', 'r', encoding='utf-8') as f:
            master_data = json.load(f)
        
        print("🏔️ NEPAL WELLNESS INDUSTRY ANALYSIS")
        print("=" * 50)
        
        # Basic statistics
        print(f"\n📊 OVERVIEW:")
        print(f"  Total Resorts Analyzed: {master_data['total_resorts']}")
        print(f"  Total Services: {master_data['summary']['total_services']}")
        print(f"  Total Packages: {master_data['summary']['total_packages']}")
        print(f"  Total Treatments: {master_data['summary']['total_treatments']}")
        print(f"  Total Testimonials: {master_data['summary']['total_testimonials']}")
        print(f"  Total Images: {master_data['summary']['total_images']}")
        
        # Analyze each resort
        print(f"\n🏆 RESORT ANALYSIS:")
        for resort in master_data['resorts']:
            print(f"\n  {resort['name']}:")
            print(f"    Services: {len(resort['services'])}")
            print(f"    Packages: {len(resort['packages'])}")
            print(f"    Treatments: {len(resort['treatments'])}")
            print(f"    Testimonials: {len(resort['testimonials'])}")
            print(f"    Data Sources: {len(resort['data_sources'])}")
        
        # Service analysis
        print(f"\n🛁 SERVICE CATEGORIES:")
        all_services = []
        for resort in master_data['resorts']:
            all_services.extend(resort['services'])
        
        # Categorize services
        service_categories = {
            'massage': [],
            'spa': [],
            'yoga': [],
            'ayurvedic': [],
            'therapy': [],
            'beauty': [],
            'wellness': [],
            'retreat': [],
            'package': [],
            'treatment': []
        }
        
        for service in all_services:
            service_lower = service.lower()
            for category in service_categories:
                if category in service_lower:
                    service_categories[category].append(service)
        
        for category, services in service_categories.items():
            if services:
                print(f"  {category.title()}: {len(services)} services")
        
        # Location analysis
        print(f"\n📍 LOCATION ANALYSIS:")
        locations = {
            'Kathmandu': 0,
            'Pokhara': 0,
            'Dhulikhel': 0,
            'Multiple': 0
        }
        
        for resort in master_data['resorts']:
            resort_name = resort['name'].lower()
            if 'kathmandu' in resort_name or 'summit' in resort_name or 'ayurveda' in resort_name or 'vyas' in resort_name:
                locations['Kathmandu'] += 1
            elif 'pokhara' in resort_name or 'tushita' in resort_name:
                locations['Pokhara'] += 1
            elif 'dhulikhel' in resort_name or 'dwarika' in resort_name:
                locations['Dhulikhel'] += 1
            elif 'senses' in resort_name:
                locations['Multiple'] += 1
        
        for location, count in locations.items():
            if count > 0:
                print(f"  {location}: {count} resorts")
        
        # Data quality analysis
        print(f"\n📈 DATA QUALITY METRICS:")
        
        # Calculate data completeness
        total_possible_data = master_data['total_resorts'] * 5  # 5 data types per resort
        actual_data = (
            sum(1 for r in master_data['resorts'] if r['services']) +
            sum(1 for r in master_data['resorts'] if r['packages']) +
            sum(1 for r in master_data['resorts'] if r['treatments']) +
            sum(1 for r in master_data['resorts'] if r['testimonials']) +
            sum(1 for r in master_data['resorts'] if r['images'])
        )
        
        completeness = (actual_data / total_possible_data) * 100
        print(f"  Data Completeness: {completeness:.1f}%")
        
        # Most comprehensive resorts
        resort_scores = []
        for resort in master_data['resorts']:
            score = len(resort['services']) + len(resort['packages']) + len(resort['treatments']) + len(resort['testimonials'])
            resort_scores.append((resort['name'], score))
        
        resort_scores.sort(key=lambda x: x[1], reverse=True)
        print(f"  Most Comprehensive Resort: {resort_scores[0][0]} ({resort_scores[0][1]} data points)")
        
        # Popular services
        print(f"\n🔥 POPULAR SERVICES:")
        service_words = []
        for service in all_services:
            words = re.findall(r'\b\w+\b', service.lower())
            service_words.extend(words)
        
        word_counts = Counter(service_words)
        common_words = [word for word, count in word_counts.most_common(10) if len(word) > 3]
        print(f"  Most common service keywords: {', '.join(common_words[:5])}")
        
        # Pricing analysis
        print(f"\n💰 PRICING INSIGHTS:")
        all_pricing = []
        for resort in master_data['resorts']:
            all_pricing.extend(resort['pricing'])
        
        if all_pricing:
            print(f"  Total pricing items found: {len(all_pricing)}")
            # Extract numeric prices
            prices = []
            for price in all_pricing:
                matches = re.findall(r'(\d+)', price)
                if matches:
                    prices.extend([int(match) for match in matches])
            
            if prices:
                avg_price = sum(prices) / len(prices)
                min_price = min(prices)
                max_price = max(prices)
                print(f"  Average price: Rs. {avg_price:.0f}")
                print(f"  Price range: Rs. {min_price} - Rs. {max_price}")
        else:
            print(f"  Pricing data needs enhancement")
        
        # Testimonial analysis
        print(f"\n💬 CUSTOMER FEEDBACK:")
        all_testimonials = []
        for resort in master_data['resorts']:
            all_testimonials.extend(resort['testimonials'])
        
        if all_testimonials:
            print(f"  Total testimonials: {len(all_testimonials)}")
            
            # Analyze sentiment keywords
            positive_words = ['amazing', 'excellent', 'great', 'wonderful', 'fantastic', 'best', 'love', 'perfect']
            negative_words = ['bad', 'terrible', 'awful', 'worst', 'hate', 'disappointing']
            
            positive_count = 0
            negative_count = 0
            
            for testimonial in all_testimonials:
                if isinstance(testimonial, dict):
                    content = testimonial.get('content', '').lower()
                else:
                    content = str(testimonial).lower()
                
                for word in positive_words:
                    if word in content:
                        positive_count += 1
                        break
                
                for word in negative_words:
                    if word in content:
                        negative_count += 1
                        break
            
            print(f"  Positive testimonials: {positive_count}")
            print(f"  Negative testimonials: {negative_count}")
            if positive_count + negative_count > 0:
                satisfaction_rate = (positive_count / (positive_count + negative_count)) * 100
                print(f"  Satisfaction rate: {satisfaction_rate:.1f}%")
        
        # Recommendations
        print(f"\n🚀 RECOMMENDATIONS:")
        print(f"  1. Focus on pricing data extraction - currently limited")
        print(f"  2. Expand to more wellness service categories (spas, yoga studios)")
        print(f"  3. Implement automated data updates")
        print(f"  4. Add geographic coordinates for mapping")
        print(f"  5. Create customer rating aggregation system")
        
        # Export insights
        insights = {
            'analysis_date': datetime.now().isoformat(),
            'total_resorts': master_data['total_resorts'],
            'total_services': master_data['summary']['total_services'],
            'total_packages': master_data['summary']['total_packages'],
            'total_treatments': master_data['summary']['total_treatments'],
            'total_testimonials': master_data['summary']['total_testimonials'],
            'data_completeness': completeness,
            'most_comprehensive_resort': resort_scores[0][0],
            'service_categories': {k: len(v) for k, v in service_categories.items() if v},
            'locations': locations
        }
        
        with open('data/wellness_industry_insights.json', 'w', encoding='utf-8') as f:
            json.dump(insights, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Analysis complete! Insights saved to data/wellness_industry_insights.json")
        
    except FileNotFoundError:
        print("❌ Master consolidated data not found. Run the data consolidator first.")
    except Exception as e:
        print(f"❌ Error analyzing data: {str(e)}")

if __name__ == '__main__':
    analyze_wellness_data() 