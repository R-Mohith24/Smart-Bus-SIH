"""
SmartBus Backend Application
A comprehensive bus tracking system for rural and tier-2 cities
"""

import os
from datetime import datetime, timedelta
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO
from dotenv import load_dotenv
from pymongo import MongoClient
import redis
import logging

# Import blueprints and modules
from routes.auth import auth_bp
from routes.passenger import passenger_bp
from routes.driver import driver_bp
from routes.admin import admin_bp
from routes.tracking import tracking_bp
from routes.sos import sos_bp
from utils.database import init_db
from utils.socket_handlers import register_socket_handlers

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)
app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)

# Initialize extensions
CORS(app, origins=os.getenv('CORS_ORIGINS', '*').split(','))
jwt = JWTManager(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Database connections
mongo_client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/smartbus'))
db = mongo_client.smartbus
redis_client = redis.from_url(os.getenv('REDIS_URL', 'redis://localhost:6379/0'))

# Make database accessible to blueprints
app.db = db
app.redis = redis_client
app.socketio = socketio

# Initialize database collections and indexes
init_db(db)

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(passenger_bp, url_prefix='/api/passenger')
app.register_blueprint(driver_bp, url_prefix='/api/driver')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(tracking_bp, url_prefix='/api/tracking')
app.register_blueprint(sos_bp, url_prefix='/api/sos')

# Register Socket.IO handlers
register_socket_handlers(socketio, db, redis_client)

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring"""
    try:
        # Check MongoDB connection
        db.command('ping')
        mongo_status = 'healthy'
    except:
        mongo_status = 'unhealthy'
    
    try:
        # Check Redis connection
        redis_client.ping()
        redis_status = 'healthy'
    except:
        redis_status = 'unhealthy'
    
    return jsonify({
        'status': 'running',
        'timestamp': datetime.utcnow().isoformat(),
        'services': {
            'mongodb': mongo_status,
            'redis': redis_status
        }
    })

# Root endpoint
@app.route('/', methods=['GET'])
def root():
    """Root endpoint with API information"""
    return jsonify({
        'app': 'SmartBus API',
        'version': '1.0.0',
        'tagline': 'Know Your Bus',
        'description': 'Real-time bus tracking and ETA prediction system',
        'endpoints': {
            'health': '/health',
            'auth': '/api/auth',
            'passenger': '/api/passenger',
            'driver': '/api/driver',
            'admin': '/api/admin',
            'tracking': '/api/tracking',
            'sos': '/api/sos'
        }
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token has expired'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({'error': 'Invalid token'}), 401

@jwt.unauthorized_loader
def unauthorized_callback(error):
    return jsonify({'error': 'Authorization required'}), 401

if __name__ == '__main__':
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    
    logger.info(f"Starting SmartBus Backend on {host}:{port}")
    socketio.run(app, host=host, port=port, debug=True)
