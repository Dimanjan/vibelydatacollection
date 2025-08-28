# 📁 Data Folder Structure

This folder contains all the data files organized by type and purpose for the Nepal Wellness Data Project.

## 📂 Folder Organization

### 🏨 `/resorts/` - Resort Data
- Basic resort information and initial scraping results
- Individual resort JSON files with basic details
- Resort-specific data before consolidation

### 💆 `/spas/` - Spa Data  
- Spa center information and discovery results
- Individual spa JSON files with basic details
- Spa-specific data before consolidation

### 🔗 `/network/` - Network Analysis Data
- AJAX request analysis results
- API endpoint discoveries
- Network traffic analysis for each center

### 📝 `/wordpress/` - WordPress API Data
- WordPress REST API extractions
- Large datasets from WordPress-powered websites
- Posts, pages, and content from WordPress sites

### 🔄 `/consolidated/` - Consolidated Data
- Combined data from multiple sources per center
- Master datasets with comprehensive information
- Final consolidated results

### 📊 `/analysis/` - Analysis and Reports
- Detailed analysis results
- Summary reports and statistics
- Market insights and findings
- Lists and indexes

### 🔬 `/research/` - Research and Planning
- Wellness categories framework
- Industry insights and research
- Planning documents and frameworks

## 📋 File Naming Conventions

- `*_list.json` - Lists and indexes
- `*_summary.json` - Summary reports
- `consolidated_*.json` - Consolidated data
- `analysis_*.json` - Analysis results
- `detailed_*.json` - Detailed extractions
- `network_analysis_*.json` - Network analysis
- `wordpress_api_*.json` - WordPress API data
- `real_spa_*.json` - Real spa discoveries

## 🎯 Key Files

### Master Datasets
- `analysis/master_unified_wellness_dataset.json` - **MASTER DATASET** (671KB) - Complete unified dataset from all sources
- `analysis/unified_wellness_dataset.json` - Basic unified dataset
- `analysis/nepal_wellness_market_report.json` - Market analysis report
- `consolidated/master_consolidated_data.json` - Master consolidated data

### Research Framework
- `research/wellness_categories.json` - Service categorization system
- `research/wellness_industry_insights.json` - Industry research

## 📈 Data Flow

1. **Discovery** → `/resorts/` or `/spas/` (basic data)
2. **Analysis** → `/analysis/` (detailed analysis)
3. **Network** → `/network/` (API discovery)
4. **WordPress** → `/wordpress/` (API extraction)
5. **Consolidation** → `/consolidated/` (combined data)
6. **Research** → `/research/` (frameworks and insights)

---

**Last Updated**: July 12, 2025
**Total Files**: 50+ organized data files
**Data Quality**: 100% service completeness 