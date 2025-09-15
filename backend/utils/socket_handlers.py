"""
Socket.IO Event Handlers for Real-time Communication
"""

from flask_socketio import emit, join_room, leave_room
from datetime import datetime
import json
import logging

logger = logging.getLogger(__name__)

def register_socket_handlers(socketio, db, redis_client):
    """Register all Socket.IO event handlers"""
    
    @socketio.on('connect')
    def handle_connect():
        """Handle client connection"""
        logger.info(f"Client connected: {request.sid}")
        emit('connected', {'message': 'Connected to SmartBus real-time service'})
    
    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection"""
        logger.info(f"Client disconnected: {request.sid}")
    
    @socketio.on('join_trip')
    def handle_join_trip(data):
        """Join a trip room for real-time updates"""
        trip_id = data.get('trip_id')
        user_id = data.get('user_id')
        
        if trip_id:
            join_room(f"trip_{trip_id}")
            logger.info(f"User {user_id} joined trip {trip_id}")
            emit('joined_trip', {'trip_id': trip_id, 'status': 'success'})
    
    @socketio.on('leave_trip')
    def handle_leave_trip(data):
        """Leave a trip room"""
        trip_id = data.get('trip_id')
        user_id = data.get('user_id')
        
        if trip_id:
            leave_room(f"trip_{trip_id}")
            logger.info(f"User {user_id} left trip {trip_id}")
            emit('left_trip', {'trip_id': trip_id, 'status': 'success'})
    
    @socketio.on('update_bus_location')
    def handle_bus_location_update(data):
        """Update bus location from driver app"""
        bus_id = data.get('bus_id')
        trip_id = data.get('trip_id')
        location = data.get('location')  # {"lat": xx, "lng": yy}
        
        if bus_id and location:
            # Update database
            db.buses.update_one(
                {'_id': bus_id},
                {
                    '$set': {
                        'current_location': location,
                        'last_updated': datetime.utcnow()
                    }
                }
            )
            
            # Store in Redis for fast access
            redis_key = f"bus_location:{bus_id}"
            redis_client.setex(
                redis_key,
                300,  # TTL: 5 minutes
                json.dumps({
                    'location': location,
                    'timestamp': datetime.utcnow().isoformat()
                })
            )
            
            # Broadcast to all users tracking this trip
            if trip_id:
                socketio.emit('bus_location_updated', {
                    'bus_id': bus_id,
                    'trip_id': trip_id,
                    'location': location,
                    'timestamp': datetime.utcnow().isoformat()
                }, room=f"trip_{trip_id}")
            
            logger.info(f"Bus {bus_id} location updated: {location}")
    
    @socketio.on('crowdsourced_update')
    def handle_crowdsourced_update(data):
        """Handle crowdsourced updates from passengers"""
        trip_id = data.get('trip_id')
        bus_id = data.get('bus_id')
        user_id = data.get('user_id')
        update_type = data.get('update_type')
        message = data.get('message')
        location = data.get('location', {})
        
        # Save to database
        update = {
            'user_id': user_id,
            'trip_id': trip_id,
            'bus_id': bus_id,
            'update_type': update_type,
            'message': message,
            'location': location,
            'upvotes': 0,
            'downvotes': 0,
            'is_verified': False,
            'created_at': datetime.utcnow()
        }
        
        result = db.crowdsourced_updates.insert_one(update)
        update['_id'] = str(result.inserted_id)
        
        # Also add to trip's crowdsourced updates
        db.trips.update_one(
            {'_id': trip_id},
            {
                '$push': {
                    'crowdsourced_updates': {
                        'user_id': user_id,
                        'message': message,
                        'update_type': update_type,
                        'timestamp': datetime.utcnow().isoformat()
                    }
                }
            }
        )
        
        # Broadcast to all users on this trip
        socketio.emit('new_crowdsourced_update', update, room=f"trip_{trip_id}")
        
        logger.info(f"Crowdsourced update for trip {trip_id}: {update_type}")
    
    @socketio.on('sos_alert')
    def handle_sos_alert(data):
        """Handle SOS alerts from passengers or drivers"""
        user_id = data.get('user_id')
        user_type = data.get('user_type')
        trip_id = data.get('trip_id')
        bus_id = data.get('bus_id')
        location = data.get('location')
        message = data.get('message', 'Emergency SOS Alert')
        
        # Save SOS alert to database
        sos_alert = {
            'user_id': user_id,
            'user_type': user_type,
            'trip_id': trip_id,
            'bus_id': bus_id,
            'location': location,
            'message': message,
            'status': 'pending',
            'created_at': datetime.utcnow()
        }
        
        result = db.sos_alerts.insert_one(sos_alert)
        sos_alert['_id'] = str(result.inserted_id)
        
        # Broadcast to admin room
        socketio.emit('new_sos_alert', sos_alert, room='admin_room')
        
        # Also broadcast to nearby drivers (if passenger SOS)
        if user_type == 'passenger' and trip_id:
            socketio.emit('passenger_sos', sos_alert, room=f"trip_{trip_id}")
        
        # Store in Redis for quick access
        redis_key = f"sos_alert:{result.inserted_id}"
        redis_client.setex(
            redis_key,
            3600,  # TTL: 1 hour
            json.dumps(sos_alert, default=str)
        )
        
        logger.warning(f"SOS Alert from {user_type} {user_id}: {message}")
        
        emit('sos_alert_sent', {'status': 'success', 'alert_id': str(result.inserted_id)})
    
    @socketio.on('vote_update')
    def handle_vote_update(data):
        """Handle upvote/downvote for crowdsourced updates"""
        update_id = data.get('update_id')
        user_id = data.get('user_id')
        vote_type = data.get('vote_type')  # 'upvote' or 'downvote'
        
        if update_id and vote_type in ['upvote', 'downvote']:
            # Check if user already voted (store in Redis)
            vote_key = f"vote:{update_id}:{user_id}"
            existing_vote = redis_client.get(vote_key)
            
            if existing_vote:
                emit('vote_error', {'message': 'Already voted'})
                return
            
            # Update vote count
            field = 'upvotes' if vote_type == 'upvote' else 'downvotes'
            db.crowdsourced_updates.update_one(
                {'_id': update_id},
                {'$inc': {field: 1}}
            )
            
            # Mark user as voted
            redis_client.setex(vote_key, 86400, vote_type)  # TTL: 24 hours
            
            # Get updated counts
            update = db.crowdsourced_updates.find_one({'_id': update_id})
            
            # Broadcast updated vote counts
            if update:
                trip_id = update.get('trip_id')
                socketio.emit('vote_updated', {
                    'update_id': update_id,
                    'upvotes': update.get('upvotes', 0),
                    'downvotes': update.get('downvotes', 0)
                }, room=f"trip_{trip_id}")
            
            emit('vote_success', {'status': 'success'})
    
    @socketio.on('join_admin')
    def handle_join_admin(data):
        """Admin joins the admin room for system-wide updates"""
        admin_id = data.get('admin_id')
        
        # Verify admin role (in production, verify JWT token)
        user = db.users.find_one({'_id': admin_id})
        if user and user.get('role') == 'admin':
            join_room('admin_room')
            logger.info(f"Admin {admin_id} joined admin room")
            emit('joined_admin', {'status': 'success'})
        else:
            emit('join_error', {'message': 'Unauthorized'})
    
    @socketio.on('driver_status_update')
    def handle_driver_status_update(data):
        """Handle driver status updates (delayed, breakdown, etc.)"""
        driver_id = data.get('driver_id')
        trip_id = data.get('trip_id')
        bus_id = data.get('bus_id')
        status = data.get('status')
        message = data.get('message', '')
        
        # Update trip status
        db.trips.update_one(
            {'_id': trip_id},
            {
                '$set': {'status': status},
                '$push': {
                    'crowdsourced_updates': {
                        'user_id': driver_id,
                        'message': f"Driver update: {message}",
                        'update_type': status,
                        'timestamp': datetime.utcnow().isoformat()
                    }
                }
            }
        )
        
        # Update bus status if needed
        if status in ['delayed', 'breakdown']:
            db.buses.update_one(
                {'_id': bus_id},
                {'$set': {'status': status}}
            )
        
        # Broadcast to passengers
        socketio.emit('driver_status_changed', {
            'trip_id': trip_id,
            'bus_id': bus_id,
            'status': status,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }, room=f"trip_{trip_id}")
        
        logger.info(f"Driver {driver_id} updated trip {trip_id} status: {status}")
