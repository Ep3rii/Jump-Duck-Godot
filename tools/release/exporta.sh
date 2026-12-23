#!/usr/bin/env bash
# Monta os arquivos de uma release: Windows (zip) e Android (apk), com as somas SHA-256.
# Exporta de uma copia limpa do ultimo commit, entao o plugin do editor, os arquivos locais e o
# export_presets.cfg da raiz nao entram nem mudam.
# Uso: bash tools/release/exporta.sh 1.2.3     -> build/release/
# Precisa dos modelos de exportacao do Godot, do SDK do Android e da chave, nestas variaveis:
#   GODOT_ANDROID_KEYSTORE_RELEASE_PATH, GODOT_ANDROID_KEYSTORE_RELEASE_USER,
#   GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD
# GODOT aponta para o executavel e PYTHON para o Python 3 (opcionais).
set -euo pipefail
cd "$(dirname "$0")/../.."
VERSAO="${1:?informe a versao, como 1.2.3}"
GODOT="${GODOT:-/c/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe}"
PYTHON="${PYTHON:-python}"
: "${GODOT_ANDROID_KEYSTORE_RELEASE_PATH:?falta a chave do Android (ver README, Publicando uma release)}"
: "${GODOT_ANDROID_KEYSTORE_RELEASE_USER:?falta o nome da chave do Android}"
: "${GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD:?falta a senha da chave do Android}"

SAIDA="$PWD/build/release"
COPIA="$(mktemp -d)"
trap 'rm -rf "$COPIA"' EXIT
rm -rf "$SAIDA"
mkdir -p "$SAIDA" "$COPIA/projeto" "$COPIA/windows"

git archive HEAD | tar -x -C "$COPIA/projeto"
"$PYTHON" tools/release/prepara_exportacao.py "$VERSAO" "$COPIA/projeto/export_presets.cfg"

# O Godot pode sair com codigo 0 mesmo com erro de exportacao: por isso o arquivo e conferido.
exporta() {
  local predefinicao="$1" arquivo="$2"
  "$GODOT" --headless --path "$COPIA/projeto" --export-release "$predefinicao" "$arquivo"
  [ -s "$arquivo" ] || { echo "exportacao de $predefinicao nao gerou $arquivo" >&2; exit 1; }
}

"$GODOT" --headless --path "$COPIA/projeto" --import
exporta "Windows Desktop" "$COPIA/windows/JumpDuck.exe"
[ -s "$COPIA/windows/JumpDuck.pck" ] || { echo "faltou JumpDuck.pck, os dados do jogo no Windows" >&2; exit 1; }
exporta "Android" "$COPIA/JumpDuck.apk"

cp LICENSE "$COPIA/windows/LICENSE.txt"
(cd "$COPIA" && "$PYTHON" -m zipfile -c "JumpDuck.zip" windows/JumpDuck.exe windows/JumpDuck.pck windows/LICENSE.txt)
mv "$COPIA/JumpDuck.zip" "$SAIDA/JumpDuck-$VERSAO-windows.zip"
mv "$COPIA/JumpDuck.apk" "$SAIDA/JumpDuck-$VERSAO-android.apk"
(cd "$SAIDA" && sha256sum -- *.zip *.apk > SHA256SUMS.txt)
ls -l "$SAIDA"
