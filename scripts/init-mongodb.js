// MongoDB initialization script for WI ORM MS
// This script runs when the MongoDB container starts for the first time

// Switch to the application database
db = db.getSiblingDB('wi_orm_demo');

// Create collections with initial data if needed
db.createCollection('logs');
db.createCollection('analytics');
db.createCollection('user_preferences');

// Create indexes for better performance
db.logs.createIndex({ "timestamp": 1 });
db.logs.createIndex({ "level": 1 });
db.logs.createIndex({ "user_id": 1 });

db.analytics.createIndex({ "event_type": 1 });
db.analytics.createIndex({ "timestamp": 1 });
db.analytics.createIndex({ "user_id": 1 });

db.user_preferences.createIndex({ "user_id": 1 }, { unique: true });

// Insert some sample data for testing
db.logs.insertMany([
  {
    user_id: "user_001",
    level: "INFO",
    message: "User logged in",
    timestamp: new Date(),
    metadata: { ip: "192.168.1.1", user_agent: "Test Agent" }
  },
  {
    user_id: "user_002",
    level: "WARN",
    message: "Failed login attempt",
    timestamp: new Date(),
    metadata: { ip: "192.168.1.2", reason: "invalid_password" }
  }
]);

print("MongoDB initialization completed for WI ORM MS");
