#!/usr/bin/env bash
# Publica/atualiza as 4 landings de carros na VPS (Caddy em Docker, ~/achadinhos).
# Uso: curl -fsSL https://raw.githubusercontent.com/rafaelgomes90/casasemapagao/landings-carros/publicar.sh | bash
set -euo pipefail
SITES="gol civic strada onix hb20 hilux corolla renegade som"
TMP=$(mktemp -d); TS=$(date +%Y%m%d%H%M%S)
curl -fsSL https://codeload.github.com/rafaelgomes90/casasemapagao/tar.gz/refs/heads/landings-carros | tar xz -C "$TMP"
SRC=$(echo "$TMP"/*/dist)
cd ~/achadinhos
cp Caddyfile "Caddyfile.bak-carros-$TS"; cp docker-compose.override.yml "docker-compose.override.yml.bak-carros-$TS"
mudou=0
for s in $SITES; do
  dom="$s.ofertadorafa.com.br"
  sudo rm -f /var/www/$s/assets/carro-1.* /var/www/$s/assets/carro-2.* /var/www/$s/fotos.txt
  sudo mkdir -p "/var/www/$s" && sudo cp -r "$SRC/$s"/. "/var/www/$s/"
  if ! grep -q "^$dom" Caddyfile; then
    mudou=1
    cat >> Caddyfile <<EOT

# $s (landing Achadinhos carros)
$dom {
	root * /srv/$s
	encode gzip
	@bloqueado path /.git* *.sh *.md *.py
	respond @bloqueado 404
	@estaticos path *.svg *.webp *.png *.jpg
	header @estaticos Cache-Control "public, max-age=604800"
	@paginas path / *.html *.js *.css *.json
	header @paginas Cache-Control "no-cache"
	file_server
}
EOT
  fi
  if ! grep -q "/var/www/$s:/srv/$s" docker-compose.override.yml; then
    mudou=1
    sed -i "s|^\(\s*\)- /var/www/natal:/srv/natal:ro\$|&\n\1- /var/www/$s:/srv/$s:ro|" docker-compose.override.yml
  fi
done
if [ "$mudou" = 1 ]; then
  sudo docker run --rm -e DOMINIO=x.example.com -v "$PWD/Caddyfile:/etc/caddy/Caddyfile:ro" caddy:2 caddy validate --config /etc/caddy/Caddyfile 2>&1 | grep -q 'Valid configuration' \
    || { echo "!! Caddyfile invalido. Revertendo."; cp "Caddyfile.bak-carros-$TS" Caddyfile; cp "docker-compose.override.yml.bak-carros-$TS" docker-compose.override.yml; exit 1; }
  sudo docker compose up -d caddy
  sleep 12
fi
rm -rf "$TMP"
echo "--- resultado:"
for s in $SITES natal tech; do printf '%-8s ' "$s"; curl -s -o /dev/null -w '%{http_code}\n' "https://$s.ofertadorafa.com.br/" || echo erro; done
