# Site vitrine sava-cyber.fr : fichiers statiques servis par Caddy (serveur web open source reconnu)
FROM caddy:2.10-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY site /srv
# Refuse la construction si la configuration est invalide
RUN caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
