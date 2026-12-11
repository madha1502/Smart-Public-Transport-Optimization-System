-- SQL analytics example 1
SELECT * FROM routes WHERE status='ACTIVE';

-- SQL analytics example 2
SELECT DISTINCT status FROM buses;

-- SQL analytics example 3
SELECT COUNT(*) AS total_buses FROM buses;

-- SQL analytics example 4
SELECT route_id,COUNT(*) AS trips FROM trips GROUP BY route_id;

-- SQL analytics example 5
SELECT route_id,COUNT(*) AS trips FROM trips GROUP BY route_id HAVING COUNT(*)>20;

-- SQL analytics example 6
SELECT r.number,SUM(p.boarding) AS boardings FROM routes r JOIN trips t ON t.route_id=r.id JOIN passenger_counts p ON p.trip_id=t.id GROUP BY r.id,r.number;

-- SQL analytics example 7
SELECT stop_id,SUM(boarding) AS boardings FROM passenger_counts GROUP BY stop_id ORDER BY boardings DESC LIMIT 10;

-- SQL analytics example 8
SELECT route_id,AVG(load) AS average_load FROM passenger_counts p JOIN trips t ON p.trip_id=t.id GROUP BY route_id;

-- SQL analytics example 9
SELECT route_id,MAX(load) AS maximum_load FROM passenger_counts p JOIN trips t ON p.trip_id=t.id GROUP BY route_id;

-- SQL analytics example 10
SELECT route_id,AVG(speed_kmh) AS average_speed FROM traffic_data GROUP BY route_id;

-- SQL analytics example 11
SELECT route_id,COUNT(*) AS high_traffic FROM traffic_data WHERE level='HIGH' GROUP BY route_id;

-- SQL analytics example 12
SELECT bus_id,COUNT(*) AS trip_count FROM trips GROUP BY bus_id ORDER BY trip_count DESC;

-- SQL analytics example 13
SELECT driver_id,COUNT(*) AS trip_count FROM trips WHERE driver_id IS NOT NULL GROUP BY driver_id;

-- SQL analytics example 14
SELECT route_id,COUNT(DISTINCT DATE(departure)) AS operating_days FROM trips GROUP BY route_id;

-- SQL analytics example 15
SELECT route_id,AVG(TIMESTAMPDIFF(MINUTE,departure,arrival)) AS trip_minutes FROM trips GROUP BY route_id;

-- SQL analytics example 16
SELECT * FROM buses WHERE capacity>=50;

-- SQL analytics example 17
SELECT * FROM routes ORDER BY distance_km DESC;

-- SQL analytics example 18
SELECT route_id,SUM(boarding) AS weekday_boardings FROM passenger_counts p JOIN trips t ON p.trip_id=t.id WHERE WEEKDAY(p.recorded_at)<5 GROUP BY route_id;

-- SQL analytics example 19
SELECT route_id,SUM(boarding) AS weekend_boardings FROM passenger_counts p JOIN trips t ON p.trip_id=t.id WHERE WEEKDAY(p.recorded_at)>=5 GROUP BY route_id;

-- SQL analytics example 20
SELECT HOUR(recorded_at) AS hr,SUM(boarding) AS demand FROM passenger_counts GROUP BY HOUR(recorded_at) ORDER BY hr;

-- SQL analytics example 21
SELECT route_id,COUNT(*) AS observations FROM passenger_counts p JOIN trips t ON p.trip_id=t.id WHERE load>45 GROUP BY route_id;

-- SQL analytics example 22
SELECT route_id,AVG(speed_kmh) FROM traffic_data GROUP BY route_id HAVING AVG(speed_kmh)<20;

-- SQL analytics example 23
SELECT route_id,COUNT(*) AS trips FROM trips GROUP BY route_id ORDER BY trips DESC LIMIT 5;

-- SQL analytics example 24
WITH daily AS (SELECT DATE(recorded_at) d,SUM(boarding) p FROM passenger_counts GROUP BY DATE(recorded_at)) SELECT d,p FROM daily ORDER BY d;

-- SQL analytics example 25
WITH ranked AS (SELECT t.route_id,p.stop_id,SUM(p.boarding) demand,DENSE_RANK() OVER(PARTITION BY t.route_id ORDER BY SUM(p.boarding) DESC) rn FROM trips t JOIN passenger_counts p ON p.trip_id=t.id GROUP BY t.route_id,p.stop_id) SELECT * FROM ranked WHERE rn<=3;

-- SQL analytics example 26
SELECT route_id,DATE(recorded_at) d,SUM(boarding) p,SUM(SUM(boarding)) OVER(PARTITION BY route_id ORDER BY DATE(recorded_at)) running_total FROM trips t JOIN passenger_counts p ON p.trip_id=t.id GROUP BY route_id,DATE(recorded_at);

-- SQL analytics example 27
SELECT route_id,DATE(recorded_at) d,SUM(boarding) p,LAG(SUM(boarding)) OVER(PARTITION BY route_id ORDER BY DATE(recorded_at)) previous_day FROM trips t JOIN passenger_counts p ON p.trip_id=t.id GROUP BY route_id,DATE(recorded_at);

-- SQL analytics example 28
SELECT route_id,recorded_at,AVG(boarding) OVER(PARTITION BY route_id ORDER BY recorded_at ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) moving_average FROM trips t JOIN passenger_counts p ON p.trip_id=t.id;

-- SQL analytics example 29
SELECT route_id,COUNT(DISTINCT bus_id) AS buses_used FROM trips GROUP BY route_id;

-- SQL analytics example 30
SELECT route_id,MIN(departure) first_trip,MAX(departure) last_trip FROM trips GROUP BY route_id;

-- SQL analytics example 31
SELECT route_id,COUNT(*) AS traffic_samples FROM traffic_data GROUP BY route_id;

-- SQL analytics example 32
SELECT route_id,AVG(load) AS avg_load FROM trips t JOIN passenger_counts p ON p.trip_id=t.id GROUP BY route_id ORDER BY avg_load DESC;

-- SQL analytics example 33
SELECT route_id,COUNT(*) AS trip_count FROM trips WHERE status='COMPLETED' GROUP BY route_id;

-- SQL analytics example 34
SELECT route_id,COUNT(*) AS predicted_records FROM demand_predictions GROUP BY route_id;

-- SQL analytics example 35
SELECT route_id,AVG(interval_min) AS mean_interval FROM optimized_schedules GROUP BY route_id;