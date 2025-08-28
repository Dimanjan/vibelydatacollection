# VibelyData - Nepal Wellness Services Data Collection

A comprehensive data collection and analysis system for wellness services in Nepal, including resorts, spas, retreats, and salons.

## 🎯 Project Overview

This project scrapes, analyzes, and visualizes data about wellness services across Nepal, providing insights into the wellness industry landscape.

## 🏗️ Project Structure

```
vibelydata/
├── data/                    # Data storage
│   ├── analysis/           # Processed and analyzed data
│   ├── resorts/            # Individual resort data
│   ├── spas/               # Individual spa data
│   └── research/           # Research and categorization files
├── scripts/                # Python scraping and analysis scripts
├── frontend/               # React.js dashboard application
├── test/                   # Test files and experiments
└── workflow.md             # Project workflow documentation
```

## 🚀 Features

### Data Collection
- **Web Scraping**: Automated scraping of wellness service websites
- **API Integration**: WordPress REST API data extraction
- **Network Analysis**: Identification of data sources and endpoints
- **Comprehensive Data**: Services, pricing, contact info, images, testimonials

### Data Processing
- **HTML Cleaning**: Removal of HTML tags and formatting
- **Semantic Filtering**: LLM-powered content classification
- **Deduplication**: Removal of duplicate entries
- **Data Validation**: Quality checks and error handling

### Data Visualization
- **React Dashboard**: Modern, responsive web interface
- **Statistics Overview**: Key metrics and insights
- **Detailed Views**: Individual wellness center profiles
- **Search & Filter**: Easy data exploration

## 🛠️ Technology Stack

### Backend
- **Python 3.x**: Core scraping and data processing
- **BeautifulSoup**: HTML parsing
- **Requests**: HTTP client
- **JSON**: Data storage format

### Frontend
- **React 18**: UI framework
- **TypeScript**: Type safety
- **Vite**: Build tool and dev server
- **Tailwind CSS**: Styling
- **React Router**: Navigation
- **Lucide React**: Icons

### Testing
- **Vitest**: Unit testing
- **React Testing Library**: Component testing

## 📊 Data Categories

The system collects data for:
- **Resorts**: Wellness resorts and retreats
- **Spas**: Day spas and wellness centers
- **Yoga Studios**: Yoga and meditation centers
- **Ayurvedic Centers**: Traditional healing centers
- **Salons**: Beauty and wellness salons
- **Fitness Centers**: Health and fitness facilities
- **Medical Spas**: Medical wellness facilities
- **Retreat Centers**: Wellness retreats and programs

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install requests beautifulsoup4

# Run scraping scripts
python scripts/resort_scraper.py
python scripts/spa_discovery.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Data Processing
```bash
# Clean and process data
python scripts/comprehensive_data_cleanup.py
python scripts/final_html_cleanup.py

# Generate analysis
python scripts/wellness_market_analyzer.py
```

## 📈 Data Quality

The system implements multiple layers of data quality assurance:
- **HTML Cleaning**: Removes all HTML tags and formatting
- **Semantic Filtering**: Distinguishes actual services from marketing content
- **Contact Validation**: Validates and standardizes contact information
- **Deduplication**: Removes duplicate entries
- **Content Classification**: Categorizes content by type and relevance

## 🔍 Current Status

- ✅ **Phase 1**: Resort data collection completed
- ✅ **Phase 2**: Spa discovery and expansion completed
- ✅ **Phase 3**: Market analysis completed
- ✅ **Phase 4**: Data cleaning and frontend development completed
- 🚧 **Next**: Pricing data enhancement and additional features

## 📝 Workflow

The project follows a "Search, List, Execute, Iterate" workflow:
1. **Search**: Identify target websites and data sources
2. **List**: Document findings and create scraping strategies
3. **Execute**: Implement scraping scripts and collect data
4. **Iterate**: Refine and improve based on results

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is for research and educational purposes. Please respect website terms of service when scraping data.

## 🔗 Links

- [GitHub Repository](https://github.com/Dimanjan/vibelydatacollection.git)
- [Project Documentation](workflow.md)
- [Data Analysis Reports](data/analysis/)

---

**Note**: This project is designed for educational and research purposes. Always respect website terms of service and implement appropriate rate limiting when scraping data. 