#!/bin/bash

# Run migrations
alembic upgrade head

# Start App
exec "$@"
