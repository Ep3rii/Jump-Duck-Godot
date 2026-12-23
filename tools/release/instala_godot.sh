#!/usr/bin/env bash
# Instala o Godot oficial no Linux do GitHub Actions, conferindo as somas publicadas com ele.
# Uso: GODOT_VERSAO=4.8 GODOT=/caminho/do/executavel bash tools/release/instala_godot.sh [--com-modelos]
set -euo pipefail
: "${GODOT_VERSAO:?informe a versao do Godot, como 4.8}" "${GODOT:?informe onde fica o executavel}"
ORIGEM="https://github.com/godotengine/godot/releases/download/$GODOT_VERSAO-stable"
# O Godot 4.8 exige exatamente estas partes do SDK do Android; confira ao trocar GODOT_VERSAO.
PARTES_DO_SDK=("platform-tools" "build-tools;36.1.0" "platforms;android-36")
MODELOS="$HOME/.local/share/godot/export_templates/$GODOT_VERSAO.stable"
BAIXADOS="$(mktemp -d)"
trap 'rm -rf "$BAIXADOS"' EXIT

baixa() {
  curl -fsSL --retry 3 -o "$BAIXADOS/$1" "$ORIGEM/$1"
  (cd "$BAIXADOS" && grep " $1\$" SHA512-SUMS.txt | sha512sum -c -)
}

curl -fsSL --retry 3 -o "$BAIXADOS/SHA512-SUMS.txt" "$ORIGEM/SHA512-SUMS.txt"
baixa "Godot_v$GODOT_VERSAO-stable_linux.x86_64.zip"
sudo mkdir -p "$(dirname "$GODOT")"
sudo unzip -qo "$BAIXADOS/Godot_v$GODOT_VERSAO-stable_linux.x86_64.zip" -d "$(dirname "$GODOT")"
"$GODOT" --headless --version
[ "${1:-}" = "--com-modelos" ] || exit 0

if [ ! -s "$MODELOS/android_release.apk" ]; then
  baixa "Godot_v$GODOT_VERSAO-stable_export_templates.tpz"
  mkdir -p "$MODELOS"
  unzip -qoj "$BAIXADOS/Godot_v$GODOT_VERSAO-stable_export_templates.tpz" -d "$MODELOS" \
    templates/version.txt templates/android_release.apk templates/windows_release_x86_64.exe
fi
# O sdkmanager pula o que ja estiver instalado.
timeout 300 "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --install "${PARTES_DO_SDK[@]}" < <(yes) > /dev/null
mkdir -p "$HOME/.config/godot"
cat > "$HOME/.config/godot/editor_settings-$GODOT_VERSAO.tres" <<FIM
[gd_resource type="EditorSettings" format=3]

[resource]
export/android/android_sdk_path = "$ANDROID_HOME"
export/android/java_sdk_path = "${JAVA_HOME_17_X64:-$JAVA_HOME}"
FIM
