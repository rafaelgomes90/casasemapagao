#!/usr/bin/env bash
set -euo pipefail

revision=${1:-}
if [[ ! $revision =~ ^[0-9a-f]{40}$ ]]; then
  printf 'Informe o SHA completo do commit das quatro LPs.\n' >&2
  exit 2
fi

cd "$HOME/achadinhos"
[[ -f Caddyfile && -f docker-compose.override.yml ]] || {
  printf 'Caddyfile ou docker-compose.override.yml ausente em ~/achadinhos.\n' >&2
  exit 1
}

exec 9>.publicar-novos-carros.lock
flock -n 9 || { printf 'Já existe outra publicação em andamento.\n' >&2; exit 1; }

sites=(jetta golf cruze fusion)
site_files=(index.html assets/carro.jpg assets/carro-mobile.jpg assets/produtos.jpg assets/logo.png)
raw="https://raw.githubusercontent.com/rafaelgomes90/casasemapagao/$revision"
stage=$(mktemp -d)
backup=''
restaurar=0
reaplicar=0
published=()

cleanup() {
  local status=$? relative site
  trap - EXIT INT TERM
  if (( status != 0 && restaurar )); then
    set +e
    printf 'Falha na publicação. Restaurando a configuração anterior de %s.\n' "$backup" >&2
    cp "$backup/Caddyfile" Caddyfile
    cp "$backup/docker-compose.override.yml" docker-compose.override.yml
    for relative in "${published[@]}"; do
      if [[ -f "$backup/www/$relative" ]]; then
        sudo cp "$backup/www/$relative" "/var/www/$relative"
      else
        sudo rm -f "/var/www/$relative"
      fi
    done
    if (( reaplicar )); then
      sudo docker compose up -d caddy
      sudo docker compose exec -T caddy caddy reload --config /etc/caddy/Caddyfile
    fi
  fi
  rm -rf -- "$stage"
  exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

for site in "${sites[@]}"; do
  mkdir -p "$stage/dist/$site/assets"
  for relative in "${site_files[@]}" entradas.json; do
    curl -fsSL --retry 2 --connect-timeout 10 --max-time 45 \
      "$raw/dist/$site/$relative" -o "$stage/dist/$site/$relative"
    [[ -s "$stage/dist/$site/$relative" ]] || exit 1
  done
  grep -Fq "https://$site.ofertadorafa.com.br/" "$stage/dist/$site/index.html"
  grep -Eq '<meta name="rafa-meta-pixel" content="[0-9]{10,20}">' "$stage/dist/$site/index.html"
done

cp Caddyfile "$stage/Caddyfile"
cp docker-compose.override.yml "$stage/docker-compose.override.yml"
for site in "${sites[@]}"; do
  domain="$site.ofertadorafa.com.br"
  if ! grep -Eq "^${site}\.ofertadorafa\.com\.br[[:space:]]*\{" "$stage/Caddyfile"; then
    cat >> "$stage/Caddyfile" <<CADDY

# Achadinhos $site
$domain {
    root * /srv/$site
    encode gzip
    @bloqueado path /.git* *.sh *.md *.py
    respond @bloqueado 404
    @imagens path /assets/*
    header @imagens Cache-Control "public, max-age=86400"
    @pagina path / /index.html /entradas.json
    header @pagina Cache-Control "no-cache"
    file_server
}
CADDY
  fi
done

python3 - "$stage/docker-compose.override.yml" "${sites[@]}" <<'PY'
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
data = path.read_text()
missing = [slug for slug in sys.argv[2:] if f"/var/www/{slug}:/srv/{slug}:" not in data]
if missing:
    marker = re.findall(r"(?m)^([ \t]*)- /var/www/natal:/srv/natal:ro[ \t]*$", data)
    if len(marker) != 1:
        raise SystemExit("Não encontrei a montagem do Natal no Caddy para adicionar os novos volumes.")
    anchor = re.escape(marker[0]) + r"- /var/www/natal:/srv/natal:ro[ \t]*"
    lines = "".join(f"\n{marker[0]}- /var/www/{slug}:/srv/{slug}:ro" for slug in missing)
    data = re.sub(r"(?m)^" + anchor + "$", lambda matched: matched[0] + lines, data, count=1)
    path.write_text(data)
PY

caddy_changed=0
compose_changed=0
cmp -s "$stage/Caddyfile" Caddyfile || caddy_changed=1
cmp -s "$stage/docker-compose.override.yml" docker-compose.override.yml || compose_changed=1

if (( caddy_changed )); then
  sudo docker run --rm -e DOMINIO=x.example.com \
    -v "$stage/Caddyfile:/etc/caddy/Caddyfile:ro" \
    caddy:2 caddy validate --config /etc/caddy/Caddyfile
fi

backup=$(mktemp -d "$PWD/.backup-novos-carros-$(date +%Y%m%d-%H%M%S)-XXXXXX")
cp Caddyfile docker-compose.override.yml "$backup/"
restaurar=1
if (( caddy_changed )); then cp "$stage/Caddyfile" Caddyfile; fi
if (( compose_changed )); then cp "$stage/docker-compose.override.yml" docker-compose.override.yml; fi
sudo docker compose config --quiet

for site in "${sites[@]}"; do
  sudo mkdir -p "/var/www/$site/assets"
  for relative in "${site_files[@]}" entradas.json; do
    source="$stage/dist/$site/$relative"
    target="/var/www/$site/$relative"
    if [[ $relative == entradas.json ]] && sudo test -e "$target"; then continue; fi
    if sudo test -f "$target"; then
      mkdir -p "$(dirname "$backup/www/$site/$relative")"
      sudo cp "$target" "$backup/www/$site/$relative"
    fi
    published+=("$site/$relative")
    staged_target=$(sudo mktemp "$target.publish-XXXXXX")
    sudo install -m 0644 "$source" "$staged_target"
    sudo mv -f "$staged_target" "$target"
  done
done

if (( compose_changed )); then
  reaplicar=1
  sudo docker compose up -d caddy
elif (( caddy_changed )); then
  reaplicar=1
  sudo docker compose exec -T caddy caddy reload --config /etc/caddy/Caddyfile
fi

restaurar=0
printf 'Arquivos instalados. Backup: %s\n' "$backup"
failed=0
for site in "${sites[@]}"; do
  domain="$site.ofertadorafa.com.br"
  status=$(curl -sS -o /dev/null -w '%{http_code}' --connect-timeout 5 --max-time 10 "https://$domain/" 2>/dev/null) || status='indisponível'
  printf '%-30s %s\n' "$domain" "$status"
  [[ $status == 200 ]] || failed=1
done
if (( failed )); then
  printf 'Confirme se os subdomínios apontam para a VPS e se o Caddy terminou de emitir os certificados.\n' >&2
fi
