CREATE OR REPLACE VIEW vw_route_passenger_demand AS
SELECT r.id AS route_id,r.number AS route_number,r.name AS route_name,
       COALESCE(SUM(pc.boarding),0) AS total_boardings,COALESCE(AVG(pc.load),0) AS average_load
FROM routes r LEFT JOIN trips t ON t.route_id=r.id
LEFT JOIN passenger_counts pc ON pc.trip_id=t.id
GROUP BY r.id,r.number,r.name;
