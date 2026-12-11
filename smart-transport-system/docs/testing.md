# Smoke test checklist
1. GET /api/health returns ok.
2. POST /api/auth/login with demo credentials returns a bearer token.
3. Use Swagger Authorize with the token.
4. Check dashboard, route demand, peak-hours, overcrowding and predictions.
5. Add a bus as ADMIN; verify duplicate registration is rejected.
6. Run POST /api/optimization/run/{route_id}.
7. Download passenger-demand CSV.
8. Start Vite and verify dashboard charts populate.
