CREATE INDEX idx_trips_route_departure ON trips(route_id,departure);
CREATE INDEX idx_passenger_trip_recorded ON passenger_counts(trip_id,recorded_at);
CREATE INDEX idx_traffic_route_recorded ON traffic_data(route_id,recorded_at);
