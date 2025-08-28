# Wellness Data Dashboard

A modern React-based dashboard for displaying and analyzing wellness center data from Nepal.

## 🚀 Features

- **Modern Tech Stack**: React 18, TypeScript, Vite, Tailwind CSS
- **Interactive Dashboard**: Real-time statistics and data visualization
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Detailed Views**: Individual wellness center pages with comprehensive information
- **Data Visualization**: Charts and metrics for business intelligence
- **Logo Display**: Shows wellness center logos with full URLs
- **Contact Information**: Structured display of phone, email, and address data

## 🛠️ Tech Stack

- **Frontend Framework**: React 18 with TypeScript
- **Build Tool**: Vite (fast development and building)
- **Styling**: Tailwind CSS with custom components
- **Icons**: Lucide React (modern icon library)
- **Routing**: React Router DOM
- **Charts**: Recharts (if needed for future analytics)

## 📦 Installation

1. **Install Dependencies**:
   ```bash
   npm install
   ```

2. **Start Development Server**:
   ```bash
   npm run dev
   ```

3. **Build for Production**:
   ```bash
   npm run build
   ```

4. **Preview Production Build**:
   ```bash
   npm run preview
   ```

## 🌐 Access the Application

- **Development**: http://localhost:3000
- **Production**: After building, serve the `dist` folder

## 📊 Dashboard Features

### Main Dashboard
- **Statistics Cards**: Total centers, services, packages, images
- **Data Quality Metrics**: Completeness indicators for different data types
- **Wellness Center Grid**: Cards showing key information for each center
- **Logo Display**: Extracted and displayed logos from wellness centers

### Individual Center Pages
- **Contact Information**: Phone, email, and address details
- **Services List**: All available services with descriptions
- **Packages & Treatments**: Detailed information with external links
- **Quick Stats**: Summary statistics for the center
- **Logo Gallery**: High-quality logo display

## 📁 Project Structure

```
frontend/
├── public/
│   └── data/
│       └── cleaned_master_unified_wellness_dataset.json
├── src/
│   ├── components/
│   │   ├── Dashboard.tsx          # Main dashboard page
│   │   ├── WellnessCenterCard.tsx # Center card component
│   │   ├── WellnessCenterDetail.tsx # Detailed center view
│   │   ├── StatCard.tsx           # Statistics card component
│   │   └── Navbar.tsx             # Navigation component
│   ├── types/
│   │   └── wellness.ts            # TypeScript type definitions
│   ├── App.tsx                    # Main app component
│   ├── main.tsx                   # App entry point
│   └── index.css                  # Global styles
├── package.json
├── vite.config.ts
├── tailwind.config.js
└── tsconfig.json
```

## 🎨 Design System

### Colors
- **Primary**: Blue gradient (#0ea5e9 to #0c4a6e)
- **Success**: Green (#10b981)
- **Warning**: Orange (#f59e0b)
- **Error**: Red (#ef4444)
- **Neutral**: Gray scale for text and backgrounds

### Components
- **Cards**: Clean, shadowed containers with rounded corners
- **Buttons**: Primary (blue) and secondary (gray) variants
- **Icons**: Consistent Lucide React iconography
- **Typography**: Clear hierarchy with proper spacing

## 📱 Responsive Design

- **Mobile**: Single column layout with stacked cards
- **Tablet**: Two-column grid for center cards
- **Desktop**: Three-column grid with full sidebar

## 🔧 Customization

### Adding New Features
1. Create new components in `src/components/`
2. Add TypeScript types in `src/types/`
3. Update routing in `App.tsx`
4. Style with Tailwind CSS classes

### Styling Changes
- Modify `tailwind.config.js` for theme changes
- Update `src/index.css` for global styles
- Use component-specific classes for local styling

## 🚀 Deployment

### Vercel (Recommended)
1. Connect your GitHub repository
2. Vercel will automatically detect Vite
3. Deploy with zero configuration

### Netlify
1. Build the project: `npm run build`
2. Upload the `dist` folder
3. Configure redirects for React Router

### Static Hosting
1. Build: `npm run build`
2. Serve the `dist` folder with any static file server

## 📈 Data Source

The dashboard uses the cleaned wellness dataset located at:
`public/data/cleaned_master_unified_wellness_dataset.json`

This contains:
- 9 wellness centers
- 104 unique services
- 60 packages
- 76 treatments
- 36 images
- 7 logos
- Complete contact information

## 🎯 Future Enhancements

- **Advanced Analytics**: Charts and graphs for data visualization
- **Search & Filter**: Find centers by location, service type, etc.
- **Interactive Maps**: Geographic visualization of centers
- **Pricing Analysis**: Enhanced pricing data display
- **Reviews & Ratings**: Customer feedback integration
- **Booking Integration**: Direct booking capabilities

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is part of the Nepal Wellness Data Analytics initiative. 