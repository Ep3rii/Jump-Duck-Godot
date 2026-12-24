#!/usr/bin/env bash
# Bateria inteira em partes independentes, ao mesmo tempo. Cada parte e um Godot com a propria
# pasta de dados (APPDATA), entao os saves de teste nao se misturam. Todas as secoes de
# test_runner.gd rodam uma vez; a soma dos checks e conferida com ESPERADOS.
# Uso: bash tests/roda_em_partes.sh     (codigo de saida 0 = nenhuma falha)
set -u
cd "$(dirname "$0")/.." || exit 2
GODOT="${GODOT:-/c/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe}"
PASTA="$(mktemp -d)"
PARTES=("--so=base" "--so=tutorial --ate=fase1" "--so=fase2 --ate=fase3" "--so=fase4 --ate=fase5"
  "--so=fase6 --ate=fase7" "--so=fase8" "--so=cutscene_sempre" "--so=fim" "--so=migracao" "--so=premios" "--so=som" "--so=hud" "--so=softlocks" "--so=saidas_fechadas" "--so=save_estragado" "--so=ajustes_finos" "--so=camera_suave" "--so=plataforma_suave" "--so=pato_preso" "--so=transicao" "--so=fundo" "--so=saida")

# Roda um comando com a propria pasta de dados do Godot: APPDATA no Windows, XDG_DATA_HOME no Linux.
com_dados_em() {
  local pasta="$1"
  shift
  mkdir -p "$pasta"
  if command -v cygpath > /dev/null; then
    APPDATA="$(cygpath -w "$pasta")" "$@"
  else
    XDG_DATA_HOME="$pasta" "$@"
  fi
}

roda_parte() {
  local i="$1" args="$2"
  # shellcheck disable=SC2086
  com_dados_em "$PASTA/dados$i" timeout 900 "$GODOT" --headless --fixed-fps 60 --path . \
    res://tests/test_runner.tscn -- $args > "$PASTA/saida$i.txt" 2>&1
}

# Cada fase aberta direto, como com F6 no editor: o pato nasce antes do _ready dos autoloads.
CENAS_DIRETAS=(tutorial fase1 fase2 fase3 fase4 fase5 fase6 fase7 fase8 fase_final)
abre_direto() {
  local cena="$1"
  com_dados_em "$PASTA/direto_$cena" timeout 120 "$GODOT" --headless --fixed-fps 60 --quit-after 300 \
    --path . "res://scenes/$cena.tscn" > "$PASTA/direto_$cena.txt" 2>&1
}

# Script que nao compila faria todas as partes esperarem ate o limite de tempo: para aqui. O editor
# tambem roda os scripts @tool das cenas ao importar: erro neles para aqui do mesmo jeito.
quebrados="$("$GODOT" --headless --path . --import 2>&1 | grep -aE -A1 'Parse Error|Compile Error|SCRIPT ERROR')"
if [ -n "$quebrados" ]; then
  echo "$quebrados"
  echo "== scripts com erro: bateria nao comecou"
  exit 1
fi

for i in "${!PARTES[@]}"; do roda_parte "$i" "${PARTES[$i]}" & done
wait
for cena in "${CENAS_DIRETAS[@]}"; do abre_direto "$cena" & done
wait

checks=0
falhas=0
for i in "${!PARTES[@]}"; do
  saida="$PASTA/saida$i.txt"
  resumo="$(grep -aoE '^== [0-9]+ ok, [0-9]+ falha' "$saida")"
  echo "[${PARTES[$i]}] ${resumo:-NAO TERMINOU}"
  grep -aE '^  FALHA|SCRIPT ERROR|TEMPO ESGOTADO' "$saida"
  ok="$(echo "$resumo" | grep -oE '[0-9]+ ok' | tr -dc 0-9)"
  ruim="$(echo "$resumo" | grep -oE '[0-9]+ falha' | tr -dc 0-9)"
  checks=$((checks + ${ok:-0} + ${ruim:-0}))
  falhas=$((falhas + ${ruim:-1} + $(grep -acE 'SCRIPT ERROR|TEMPO ESGOTADO' "$saida")))
done
for cena in "${CENAS_DIRETAS[@]}"; do
  erros="$(grep -ac 'SCRIPT ERROR' "$PASTA/direto_$cena.txt")"
  [ "$erros" -eq 0 ] && continue
  echo "  FALHA $cena aberta direto (F6): $erros erro(s) de script"
  falhas=$((falhas + 1))
done
esperados="$(grep -oE 'ESPERADOS := [0-9]+' tests/test_runner.gd | tr -dc 0-9)"
if [ "$checks" -lt "$esperados" ]; then
  echo "FALTARAM CHECKS: $checks de $esperados (alguma secao abortou no meio)"
  falhas=$((falhas + 1))
fi
echo "== TOTAL: $checks checks, $falhas falha(s)   (saidas em $PASTA)"
[ "$falhas" -eq 0 ]
