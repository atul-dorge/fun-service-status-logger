#!/bin/sh
cp /etc/secrets/credentials.json /app/credentials.json
cp /etc/secrets/token.json /app/token.json
exec python src/main.py
