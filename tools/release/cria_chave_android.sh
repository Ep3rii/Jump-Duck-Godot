#!/usr/bin/env bash
# Cria, uma vez so, a chave que assina o jogo no Android e guarda os segredos no GitHub para as releases.
# GUARDE UMA COPIA DA PASTA: sem esta chave, o celular recusa as atualizacoes e so aceita reinstalar.
# Uso: bash tools/release/cria_chave_android.sh [pasta]     (padrao: ~/jump-duck-chave-android)
set -euo pipefail
umask 077
REPO="Ep3rii/Jump-Duck-Godot"
PASTA="${1:-$HOME/jump-duck-chave-android}"
NOME="jumpduck"
CHAVE="$PASTA/jumpduck.keystore"
[ ! -e "$CHAVE" ] || { echo "ja existe uma chave em $CHAVE: nada foi mudado" >&2; exit 1; }
gh auth status > /dev/null

mkdir -p "$PASTA"
SENHA="$(openssl rand -hex 24)"
export SENHA
printf '%s\n' "$SENHA" > "$PASTA/senha.txt"
keytool -genkeypair -keystore "$CHAVE" -storetype PKCS12 -alias "$NOME" -storepass:env SENHA -keypass:env SENHA \
  -keyalg RSA -keysize 4096 -validity 10000 -dname "CN=Jump Duck"

base64 < "$CHAVE" | tr -d '\r\n' | gh secret set ANDROID_KEYSTORE_BASE64 -R "$REPO"
printf '%s' "$SENHA" | gh secret set ANDROID_KEYSTORE_PASSWORD -R "$REPO"
printf '%s' "$NOME" | gh secret set ANDROID_KEYSTORE_ALIAS -R "$REPO"
echo "chave e senha em $PASTA: guarde uma copia fora deste computador"
