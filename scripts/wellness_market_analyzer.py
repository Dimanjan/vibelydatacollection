import json
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter, defaultdict
import re

def load_unified_dataset():
    """Load the unified wellness dataset"""
    try:
        with open('data/analysis/unified_wellness_dataset.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ Unified dataset not found. Please run wellness_data_merger.py first.")
        return None

def analyze_market_overview(data):
    """Analyze overall market overview"""
    
    print("🏔️ NEPAL WELLNESS MARKET OVERVIEW")
    print("=" * 50)
    
    total_centers = data['metadata']['total_wellness_centers']
    stats = data['statistics']
    
    print(f"📊 MARKET SIZE:")
    print(f"  Total wellness centers: {total_centers}")
    print(f"  Resorts: {len([c for c in data['wellness_centers'] if c['type'] == 'resort'])}")
    print(f"  Spas: {len([c for c in data['wellness_centers'] if c['type'] == 'spa'])}")
    
    print(f"\n📍 GEOGRAPHIC DISTRIBUTION:")
    for location, count in stats['by_location'].items():
        percentage = (count / total_centers) * 100
        print(f"  {location}: {count} centers ({percentage:.1f}%)")
    
    print(f"\n🏷️ CATEGORY BREAKDOWN:")
    for category, count in stats['by_category'].items():
        percentage = (count / total_centers) * 100
        print(f"  {category}: {count} centers ({percentage:.1f}%)")
    
    return {
        'total_centers': total_centers,
        'geographic_distribution': stats['by_location'],
        'category_breakdown': stats['by_category']
    }

def analyze_service_landscape(data):
    """Analyze the service landscape across wellness centers"""
    
    print(f"\n🛁 SERVICE LANDSCAPE ANALYSIS")
    print("=" * 50)
    
    service_stats = data['statistics']['by_service_type']
    total_services = sum(service_stats.values())
    
    print(f"📊 SERVICE DISTRIBUTION:")
    print(f"  Total services offered: {total_services}")
    
    # Sort services by popularity
    sorted_services = sorted(service_stats.items(), key=lambda x: x[1], reverse=True)
    
    print(f"\n🏆 MOST POPULAR SERVICE CATEGORIES:")
    for service_type, count in sorted_services[:5]:
        percentage = (count / total_services) * 100
        print(f"  {service_type.replace('_', ' ').title()}: {count} services ({percentage:.1f}%)")
    
    # Analyze service offerings by center type
    resort_services = defaultdict(int)
    spa_services = defaultdict(int)
    
    for center in data['wellness_centers']:
        for service_type, services in center['service_categories'].items():
            if center['type'] == 'resort':
                resort_services[service_type] += len(services)
            else:
                spa_services[service_type] += len(services)
    
    print(f"\n🏨 RESORT SERVICES:")
    for service_type, count in sorted(resort_services.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            print(f"  {service_type.replace('_', ' ').title()}: {count} services")
    
    print(f"\n💆 SPA SERVICES:")
    for service_type, count in sorted(spa_services.items(), key=lambda x: x[1], reverse=True):
        if count > 0:
            print(f"  {service_type.replace('_', ' ').title()}: {count} services")
    
    return {
        'total_services': total_services,
        'service_distribution': service_stats,
        'resort_services': dict(resort_services),
        'spa_services': dict(spa_services)
    }

def analyze_pricing_landscape(data):
    """Analyze pricing landscape and affordability"""
    
    print(f"\n💰 PRICING LANDSCAPE ANALYSIS")
    print("=" * 50)
    
    pricing_insights = data['statistics']['pricing_insights']
    
    if pricing_insights['price_range']['average']:
        print(f"📊 PRICING OVERVIEW:")
        print(f"  Average price: Rs. {pricing_insights['price_range']['average']:.0f}")
        print(f"  Price range: Rs. {pricing_insights['price_range']['min']} - Rs. {pricing_insights['price_range']['max']}")
        
        print(f"\n💵 PRICE CATEGORIES:")
        for category, prices in pricing_insights['price_categories'].items():
            if prices:
                print(f"  {category.replace('_', ' ').title()}: {len(prices)} services")
                if category == 'budget':
                    print(f"    Range: Rs. 0 - 1,000")
                elif category == 'mid_range':
                    print(f"    Range: Rs. 1,001 - 3,000")
                elif category == 'premium':
                    print(f"    Range: Rs. 3,001 - 5,000")
                elif category == 'luxury':
                    print(f"    Range: Rs. 5,000+")
    else:
        print("⚠️ No pricing data available")
    
    # Analyze pricing by center type
    resort_pricing = []
    spa_pricing = []
    
    for center in data['wellness_centers']:
        pricing_data = center.get('pricing', [])
        if center['type'] == 'resort':
            resort_pricing.extend(pricing_data)
        else:
            spa_pricing.extend(pricing_data)
    
    print(f"\n🏨 RESORT PRICING:")
    print(f"  Total pricing entries: {len(resort_pricing)}")
    
    print(f"\n💆 SPA PRICING:")
    print(f"  Total pricing entries: {len(spa_pricing)}")
    
    return {
        'pricing_insights': pricing_insights,
        'resort_pricing_count': len(resort_pricing),
        'spa_pricing_count': len(spa_pricing)
    }

def analyze_competitive_landscape(data):
    """Analyze competitive landscape and market positioning"""
    
    print(f"\n🏆 COMPETITIVE LANDSCAPE ANALYSIS")
    print("=" * 50)
    
    # Analyze centers by service richness
    service_richness = []
    for center in data['wellness_centers']:
        total_services = sum(len(services) for services in center['service_categories'].values())
        service_richness.append({
            'name': center['name'],
            'type': center['type'],
            'category': center['category'],
            'total_services': total_services,
            'service_categories': len([s for s in center['service_categories'].values() if s])
        })
    
    # Sort by service richness
    service_richness.sort(key=lambda x: x['total_services'], reverse=True)
    
    print(f"🏆 TOP 5 MOST COMPREHENSIVE CENTERS:")
    for i, center in enumerate(service_richness[:5], 1):
        print(f"  {i}. {center['name']} ({center['type']})")
        print(f"     Services: {center['total_services']}, Categories: {center['service_categories']}")
    
    # Analyze unique service offerings
    unique_services = set()
    for center in data['wellness_centers']:
        for services in center['service_categories'].values():
            unique_services.update(services)
    
    print(f"\n🎯 MARKET DIVERSITY:")
    print(f"  Unique services offered: {len(unique_services)}")
    
    # Analyze market gaps
    service_coverage = defaultdict(int)
    for center in data['wellness_centers']:
        for service_type, services in center['service_categories'].items():
            if services:
                service_coverage[service_type] += 1
    
    print(f"\n📈 SERVICE COVERAGE:")
    for service_type, coverage in service_coverage.items():
        percentage = (coverage / len(data['wellness_centers'])) * 100
        print(f"  {service_type.replace('_', ' ').title()}: {coverage} centers ({percentage:.1f}%)")
    
    return {
        'service_richness': service_richness,
        'unique_services': len(unique_services),
        'service_coverage': dict(service_coverage)
    }

def analyze_data_quality(data):
    """Analyze data quality and completeness"""
    
    print(f"\n📈 DATA QUALITY ANALYSIS")
    print("=" * 50)
    
    quality = data['statistics']['data_quality']
    
    print(f"📊 COMPLETENESS METRICS:")
    print(f"  Service completeness: {quality['service_completeness']:.1f}%")
    print(f"  Pricing completeness: {quality['pricing_completeness']:.1f}%")
    print(f"  Contact completeness: {quality['contact_completeness']:.1f}%")
    
    # Analyze data sources
    data_sources = defaultdict(int)
    for center in data['wellness_centers']:
        for source in center.get('data_sources', []):
            data_sources[source] += 1
    
    print(f"\n📚 DATA SOURCES:")
    for source, count in data_sources.items():
        percentage = (count / len(data['wellness_centers'])) * 100
        print(f"  {source}: {count} centers ({percentage:.1f}%)")
    
    return {
        'quality_metrics': quality,
        'data_sources': dict(data_sources)
    }

def generate_market_insights(data):
    """Generate actionable market insights"""
    
    print(f"\n💡 MARKET INSIGHTS & RECOMMENDATIONS")
    print("=" * 50)
    
    # Market size insights
    total_centers = data['metadata']['total_wellness_centers']
    
    print(f"🎯 MARKET OPPORTUNITIES:")
    
    # Service gap analysis
    service_stats = data['statistics']['by_service_type']
    if service_stats.get('fitness', 0) < 5:
        print(f"  • Fitness services are underrepresented - opportunity for gym/wellness centers")
    
    if service_stats.get('beauty_treatments', 0) < 10:
        print(f"  • Beauty treatments have growth potential")
    
    # Geographic opportunities
    locations = data['statistics']['by_location']
    if locations.get('Pokhara', 0) < 3:
        print(f"  • Pokhara market has room for expansion")
    
    if locations.get('Dhulikhel', 0) < 2:
        print(f"  • Dhulikhel area shows potential for wellness tourism")
    
    print(f"\n📊 COMPETITIVE ADVANTAGES:")
    
    # Find centers with unique offerings
    unique_offerings = []
    for center in data['wellness_centers']:
        ayurvedic_services = len(center['service_categories'].get('ayurvedic', []))
        if ayurvedic_services > 5:
            unique_offerings.append(f"• {center['name']} - Strong Ayurvedic focus ({ayurvedic_services} services)")
    
    if unique_offerings:
        print(f"  Ayurvedic Specialists:")
        for offering in unique_offerings[:3]:
            print(f"    {offering}")
    
    print(f"\n🚀 GROWTH RECOMMENDATIONS:")
    print(f"  • Focus on digital presence and online booking")
    print(f"  • Develop wellness packages combining multiple services")
    print(f"  • Target international wellness tourists")
    print(f"  • Invest in staff training for premium services")
    print(f"  • Consider seasonal wellness programs")

def create_market_report(data):
    """Create a comprehensive market report"""
    
    print("🏔️ GENERATING NEPAL WELLNESS MARKET REPORT")
    print("=" * 60)
    
    # Run all analyses
    market_overview = analyze_market_overview(data)
    service_landscape = analyze_service_landscape(data)
    pricing_landscape = analyze_pricing_landscape(data)
    competitive_landscape = analyze_competitive_landscape(data)
    data_quality = analyze_data_quality(data)
    generate_market_insights(data)
    
    # Compile comprehensive report
    report = {
        'report_metadata': {
            'generated_at': datetime.now().isoformat(),
            'data_version': data['metadata']['version'],
            'total_centers_analyzed': data['metadata']['total_wellness_centers']
        },
        'market_overview': market_overview,
        'service_landscape': service_landscape,
        'pricing_landscape': pricing_landscape,
        'competitive_landscape': competitive_landscape,
        'data_quality': data_quality,
        'key_findings': {
            'total_wellness_centers': data['metadata']['total_wellness_centers'],
            'total_services': service_landscape['total_services'],
            'unique_services': competitive_landscape['unique_services'],
            'service_completeness': data['statistics']['data_quality']['service_completeness'],
            'pricing_completeness': data['statistics']['data_quality']['pricing_completeness']
        }
    }
    
    # Save report
    with open('data/analysis/nepal_wellness_market_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ MARKET REPORT SAVED TO: data/analysis/nepal_wellness_market_report.json")
    
    return report

def main():
    """Main function to run the wellness market analysis"""
    
    # Load data
    data = load_unified_dataset()
    if not data:
        return
    
    # Generate comprehensive market report
    report = create_market_report(data)
    
    print(f"\n🎉 NEPAL WELLNESS MARKET ANALYSIS COMPLETE!")
    print(f"  Centers analyzed: {report['key_findings']['total_wellness_centers']}")
    print(f"  Services catalogued: {report['key_findings']['total_services']}")
    print(f"  Unique services: {report['key_findings']['unique_services']}")
    print(f"  Data quality: {report['key_findings']['service_completeness']:.1f}% complete")

if __name__ == '__main__':
    main() 