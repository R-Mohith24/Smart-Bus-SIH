"""
Database Initialization and Utilities
"""

from pymongo import ASCENDING, GEOSPHERE, TEXT
import logging

logger = logging.getLogger(__name__)

def init_db(db):
    """Initialize database collections and indexes"""
    
    # Create collections
    collections = [
        'users', 'buses', 'routes', 'trips', 'ratings',
        'sos_alerts', 'crowdsourced_updates', 'notifications',
        'analytics'
    ]
    
    for collection in collections:
        if collection not in db.list_collection_names():
            db.create_collection(collection)
            logger.info(f"Created collection: {collection}")
    
    # Create indexes for better query performance
    
    # User indexes
    db.users.create_index([('email', ASCENDING)], unique=True)
    db.users.create_index([('phone', ASCENDING)], unique=True)
    db.users.create_index([('role', ASCENDING)])
    
    # Bus indexes
    db.buses.create_index([('bus_number', ASCENDING)], unique=True)
    db.buses.create_index([('registration_number', ASCENDING)], unique=True)
    db.buses.create_index([('status', ASCENDING)])
    db.buses.create_index([('current_location', GEOSPHERE)])
    
    # Route indexes
    db.routes.create_index([('route_number', ASCENDING)], unique=True)
    db.routes.create_index([('source', TEXT), ('destination', TEXT)])
    
    # Trip indexes
    db.trips.create_index([('bus_id', ASCENDING)])
    db.trips.create_index([('route_id', ASCENDING)])
    db.trips.create_index([('driver_id', ASCENDING)])
    db.trips.create_index([('status', ASCENDING)])
    db.trips.create_index([('scheduled_departure', ASCENDING)])
    
    # Rating indexes
    db.ratings.create_index([('user_id', ASCENDING)])
    db.ratings.create_index([('bus_id', ASCENDING)])
    db.ratings.create_index([('driver_id', ASCENDING)])
    db.ratings.create_index([('trip_id', ASCENDING)])
    
    # SOS Alert indexes
    db.sos_alerts.create_index([('status', ASCENDING)])
    db.sos_alerts.create_index([('created_at', ASCENDING)])
    db.sos_alerts.create_index([('location', GEOSPHERE)])
    
    # Crowdsourced Update indexes
    db.crowdsourced_updates.create_index([('trip_id', ASCENDING)])
    db.crowdsourced_updates.create_index([('bus_id', ASCENDING)])
    db.crowdsourced_updates.create_index([('created_at', ASCENDING)])
    
    # Notification indexes
    db.notifications.create_index([('user_id', ASCENDING)])
    db.notifications.create_index([('is_read', ASCENDING)])
    db.notifications.create_index([('created_at', ASCENDING)])
    
    # Analytics indexes
    db.analytics.create_index([('date', ASCENDING)], unique=True)
    
    logger.info("Database initialization complete")
    
    # Insert sample data for testing
    insert_sample_data(db)

def insert_sample_data(db):
    """Insert sample data for testing"""
    
    # Check if data already exists
    if db.routes.count_documents({}) > 0:
        logger.info("Sample data already exists")
        return
    
    # Sample routes
    sample_routes = [
        {
            "route_number": "R001",
            "name": "City Center - Airport",
            "source": "City Center",
            "destination": "Airport",
            "stops": [
                {"name": "City Center", "lat": 28.6139, "lng": 77.2090, "arrival_time": "08:00"},
                {"name": "Market Square", "lat": 28.6239, "lng": 77.2190, "arrival_time": "08:15"},
                {"name": "Tech Park", "lat": 28.6339, "lng": 77.2290, "arrival_time": "08:30"},
                {"name": "Highway Junction", "lat": 28.6439, "lng": 77.2390, "arrival_time": "08:45"},
                {"name": "Airport", "lat": 28.6539, "lng": 77.2490, "arrival_time": "09:00"}
            ],
            "total_distance": 25.5,
            "estimated_duration": 60,
            "fare": 50.0,
            "is_active": True
        },
        {
            "route_number": "R002",
            "name": "Railway Station - Tech Hub",
            "source": "Railway Station",
            "destination": "Tech Hub",
            "stops": [
                {"name": "Railway Station", "lat": 28.5839, "lng": 77.1890, "arrival_time": "07:30"},
                {"name": "Old Town", "lat": 28.5939, "lng": 77.1990, "arrival_time": "07:45"},
                {"name": "University", "lat": 28.6039, "lng": 77.2090, "arrival_time": "08:00"},
                {"name": "Tech Hub", "lat": 28.6139, "lng": 77.2190, "arrival_time": "08:15"}
            ],
            "total_distance": 18.0,
            "estimated_duration": 45,
            "fare": 35.0,
            "is_active": True
        }
    ]
    
    # Sample buses
    sample_buses = [
        {
            "bus_number": "PB-01-1234",
            "registration_number": "PB01AB1234",
            "capacity": 50,
            "current_occupancy": 0,
            "status": "inactive",
            "features": ["AC", "GPS", "CCTV"],
            "current_location": {"lat": 28.6139, "lng": 77.2090}
        },
        {
            "bus_number": "PB-02-5678",
            "registration_number": "PB02CD5678",
            "capacity": 40,
            "current_occupancy": 0,
            "status": "inactive",
            "features": ["GPS", "CCTV"],
            "current_location": {"lat": 28.5839, "lng": 77.1890}
        }
    ]
    
    # Insert sample data
    db.routes.insert_many(sample_routes)
    db.buses.insert_many(sample_buses)
    
    logger.info("Sample data inserted successfully")
