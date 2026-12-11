```mermaid
erDiagram
 DEPOTS ||--o{ BUSES : houses
 ROUTES ||--o{ ROUTE_STOPS : contains
 STOPS ||--o{ ROUTE_STOPS : appears_in
 BUSES ||--o{ TRIPS : operates
 ROUTES ||--o{ TRIPS : serves
 DRIVERS ||--o{ TRIPS : drives
 TRIPS ||--o{ PASSENGER_COUNTS : records
 STOPS ||--o{ PASSENGER_COUNTS : measured_at
 ROUTES ||--o{ TRAFFIC_DATA : experiences
 ROUTES ||--o{ DEMAND_PREDICTIONS : forecasts
 ROUTES ||--o{ OPTIMIZED_SCHEDULES : recommends
 USERS ||--o{ SYSTEM_AUDIT_LOGS : performs
```
