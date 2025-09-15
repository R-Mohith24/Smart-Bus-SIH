# 🚌 SmartBus - Know Your Bus
> A rural-friendly real-time bus tracking and ETA prediction system

![SmartBus Logo](docs/images/logo.png)

## 🎯 Overview
SmartBus is a comprehensive public transport solution designed for tier-2 cities and rural areas. It provides real-time bus tracking, AI-powered ETA predictions, and crowdsourced updates to improve commuter experience.

### ✨ Key Features
- 📍 **Live GPS Tracking** - Real-time bus location on interactive maps
- ⏰ **Smart ETA Prediction** - AI-powered arrival time estimation with Google Maps API
- 👥 **Crowdsourced Updates** - Community-driven status reporting
- 🆘 **Emergency SOS System** - Instant alerts for passenger/driver safety
- 📳 **Haptic Alerts** - Vibration notifications for arrival/departure
- ⭐ **Rating System** - Rate buses, drivers, and overall experience
- 📱 **Offline Support** - Works in low-bandwidth rural areas

## 🏗️ Architecture

### Three Portal System:
1. **Passenger App** - Primary mobile application for commuters
2. **Driver Portal** - Simple interface for bus operators
3. **Admin Dashboard** - Management and analytics platform

## 🛠️ Tech Stack

### Frontend
- **React Native** - Cross-platform mobile development
- **React Navigation** - App navigation
- **Lottie** - Smooth animations
- **React Native Animatable** - UI animations
- **React Native Maps** - Google Maps integration

### Backend
- **Flask** - Python web framework
- **MongoDB** - NoSQL database
- **Redis** - Caching and real-time updates
- **Socket.io** - Real-time communication
- **JWT** - Authentication

### Services
- **Google Maps API** - Maps and traffic data
- **Firebase Cloud Messaging** - Push notifications
- **TensorFlow** - ML model for ETA prediction fallback

## 🚀 Getting Started

### Prerequisites
- Node.js (v16+)
- Python (3.8+)
- MongoDB
- React Native development environment
- Google Maps API key

### Installation

#### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
python app.py
```

#### Frontend Setup
```bash
cd frontend
npm install
# iOS only
cd ios && pod install && cd ..
# Configure Google Maps API key
npm run android  # or npm run ios
```

## 📱 Features by Portal

### Passenger App
- View nearby buses on map
- Search routes and destinations
- Get real-time ETA
- Report bus status (delayed, crowded, etc.)
- Emergency SOS button
- Rate buses and drivers
- Receive haptic feedback alerts
- Offline mode with cached data

### Driver Portal
- Start/end trips
- Update bus status
- Report delays or issues
- View passenger count
- Emergency assistance
- Route navigation

### Admin Dashboard
- Manage buses, drivers, and routes
- Real-time fleet monitoring
- Analytics and reports
- Handle complaints and SOS alerts
- Performance metrics
- User management

## 🎨 UI/UX Features
- Modern, flashy interface with smooth animations
- Rural-friendly design with large buttons and clear text
- Multilingual support
- Low data consumption mode
- Accessibility features

## 📊 API Documentation
API documentation is available at `/backend/docs/api.md`

## 🤝 Contributing
We welcome contributions! Please see `CONTRIBUTING.md` for guidelines.

## 📝 License
This project is licensed under the MIT License - see `LICENSE` file for details.

## 👥 Team
Developed for Smart India Hackathon 2024

## 📞 Support
For issues and questions, please open a GitHub issue or contact support@smartbus.app

---
**SmartBus** - Making public transport smarter, one ride at a time! 🚌✨
