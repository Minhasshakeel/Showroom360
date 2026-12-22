# Flask API

Tenant scoping is enforced by deriving showroom_id from the authenticated user token; never accept showroom_id from client input for tenant-owned writes. Add migrations with `flask --app api.index db init` (once), then `db migrate` and `db upgrade`.
