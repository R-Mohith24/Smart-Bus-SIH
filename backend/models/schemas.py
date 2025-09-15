"""
MongoDB Schema Definitions for SmartBus
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from marshmallow import Schema, fields, validate, post_load
import bcrypt

class UserRole(Enum):
    PASSENGER = "passenger"
    DRIVER = "driver"
    ADMIN = "admin"

class BusStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    DELAYED = "delayed"

class TripStatus(Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class SOSStatus(Enum):
    PENDING = "pending"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"

# User Schema
class UserSchema(Schema):
    _id = fields.Str(dump_only=True)
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)
    name = fields.Str(required=True)
    phone = fields.Str(required=True, validate=validate.Regexp(r'^\+?[1-9]\d{9,14}$'))
    role = fields.Str(required=True, validate=validate.OneOf([r.value for r in UserRole]))
    profile_pic = fields.Str(missing=None)
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)
    updated_at = fields.DateTime(dump_only=True, default=datetime.utcnow)
    is_active = fields.Bool(default=True)
    device_tokens = fields.List(fields.Str(), missing=[])  # For push notifications
    preferred_language = fields.Str(default="en")
    
    @post_load
    def hash_password(self, data, **kwargs):
        if 'password' in data:
            data['password'] = bcrypt.hashpw(
                data['password'].encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
        return data

# Bus Schema
class BusSchema(Schema):
    _id = fields.Str(dump_only=True)
    bus_number = fields.Str(required=True)
    registration_number = fields.Str(required=True)
    capacity = fields.Int(required=True, validate=validate.Range(min=10, max=100))
    current_occupancy = fields.Int(default=0)
    status = fields.Str(default=BusStatus.INACTIVE.value)
    current_location = fields.Dict(keys=fields.Str(), values=fields.Float(), missing={})
    # current_location format: {"lat": 28.6139, "lng": 77.2090}
    last_updated = fields.DateTime(dump_only=True)
    driver_id = fields.Str(missing=None)
    route_id = fields.Str(missing=None)
    features = fields.List(fields.Str(), missing=[])  # AC, WiFi, etc.
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)

# Route Schema
class RouteSchema(Schema):
    _id = fields.Str(dump_only=True)
    route_number = fields.Str(required=True)
    name = fields.Str(required=True)
    source = fields.Str(required=True)
    destination = fields.Str(required=True)
    stops = fields.List(fields.Dict(), required=True)
    # stops format: [{"name": "Stop 1", "lat": 28.6139, "lng": 77.2090, "arrival_time": "08:30"}]
    total_distance = fields.Float(required=True)  # in kilometers
    estimated_duration = fields.Int(required=True)  # in minutes
    fare = fields.Float(required=True)
    is_active = fields.Bool(default=True)
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)

# Trip Schema
class TripSchema(Schema):
    _id = fields.Str(dump_only=True)
    bus_id = fields.Str(required=True)
    route_id = fields.Str(required=True)
    driver_id = fields.Str(required=True)
    status = fields.Str(default=TripStatus.SCHEDULED.value)
    scheduled_departure = fields.DateTime(required=True)
    actual_departure = fields.DateTime(missing=None)
    scheduled_arrival = fields.DateTime(required=True)
    actual_arrival = fields.DateTime(missing=None)
    current_stop_index = fields.Int(default=0)
    passenger_count = fields.Int(default=0)
    crowdsourced_updates = fields.List(fields.Dict(), missing=[])
    # crowdsourced_updates format: [{"user_id": "xxx", "message": "Bus is delayed", "timestamp": "2024-01-01T10:00:00"}]
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)

# Rating Schema
class RatingSchema(Schema):
    _id = fields.Str(dump_only=True)
    user_id = fields.Str(required=True)
    trip_id = fields.Str(required=True)
    bus_id = fields.Str(required=True)
    driver_id = fields.Str(required=True)
    bus_condition_rating = fields.Int(required=True, validate=validate.Range(min=1, max=5))
    driver_rating = fields.Int(required=True, validate=validate.Range(min=1, max=5))
    overall_rating = fields.Int(required=True, validate=validate.Range(min=1, max=5))
    comment = fields.Str(missing="")
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)

# SOS Alert Schema
class SOSSchema(Schema):
    _id = fields.Str(dump_only=True)
    user_id = fields.Str(required=True)
    user_type = fields.Str(required=True, validate=validate.OneOf(['passenger', 'driver']))
    trip_id = fields.Str(missing=None)
    bus_id = fields.Str(missing=None)
    location = fields.Dict(keys=fields.Str(), values=fields.Float(), required=True)
    message = fields.Str(missing="Emergency SOS Alert")
    status = fields.Str(default=SOSStatus.PENDING.value)
    responded_by = fields.Str(missing=None)
    response_time = fields.DateTime(missing=None)
    resolution_notes = fields.Str(missing="")
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)

# Crowdsourced Update Schema
class CrowdsourcedUpdateSchema(Schema):
    _id = fields.Str(dump_only=True)
    user_id = fields.Str(required=True)
    trip_id = fields.Str(required=True)
    bus_id = fields.Str(required=True)
    update_type = fields.Str(required=True, validate=validate.OneOf([
        'delayed', 'crowded', 'breakdown', 'accident', 'traffic', 'on_time', 'other'
    ]))
    message = fields.Str(required=True)
    location = fields.Dict(keys=fields.Str(), values=fields.Float(), missing={})
    upvotes = fields.Int(default=0)
    downvotes = fields.Int(default=0)
    is_verified = fields.Bool(default=False)
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)

# Notification Schema
class NotificationSchema(Schema):
    _id = fields.Str(dump_only=True)
    user_id = fields.Str(required=True)
    title = fields.Str(required=True)
    message = fields.Str(required=True)
    type = fields.Str(required=True, validate=validate.OneOf([
        'arrival', 'departure', 'delay', 'sos', 'update', 'general'
    ]))
    data = fields.Dict(missing={})  # Additional data for the notification
    is_read = fields.Bool(default=False)
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)

# Analytics Schema
class AnalyticsSchema(Schema):
    _id = fields.Str(dump_only=True)
    date = fields.Date(required=True)
    total_trips = fields.Int(default=0)
    total_passengers = fields.Int(default=0)
    total_delays = fields.Int(default=0)
    average_delay_minutes = fields.Float(default=0.0)
    total_sos_alerts = fields.Int(default=0)
    average_rating = fields.Float(default=0.0)
    busiest_route = fields.Str(missing="")
    busiest_time = fields.Str(missing="")
    revenue = fields.Float(default=0.0)
    created_at = fields.DateTime(dump_only=True, default=datetime.utcnow)
