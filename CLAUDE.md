# Jump Duck — regras do projeto

Jogo de plataforma 2D em pixel art, Godot 4.8 (GDScript). Responda sempre em português do Brasil.

## Regras fixas do dono

- Nunca edite nem faça commit de `project.godot`.
- Commit local primeiro; antes de qualquer push, pergunte "Enviar agora?". Push só para `Ep3rii/Jump-Duck-Godot` (origin/main).
- Arte: pixel art 1:1, paleta Endesga 32, contorno de 1 px por família, toda animação com 16 quadros distintos. Peças novas em scripts novos `tools/arte/revisao_NN_*.py`, conferidas com `python tools/arte/verifica_arte.py`.
- Fases geradas não se editam à mão: `tools/fases/topo_longo.py` (fase_final), `corredor_longo.py` (fase4), `trono_longo.py` (fase5), `escadaria_longa.py` (fase6), `vento_longo.py` (fase7), `poco_longo.py` (fase8), `fase1_longa.py` (tutorial), `caminho_longo.py` (fase1), `brejo_longo.py` (fase2), `jacare_longo.py` (fase3); depois deles, `pena_secreta.py` (tutorial e fase1–3).

## Comandos

```bash
G="/c/Program Files (x86)/Steam/steamapps/common/Godot Engine/godot.windows.opt.tools.64.exe"
"$G" --headless --path . --import                                   # importar
bash tests/roda_em_partes.sh                                       # bateria inteira, em partes (1 a 2 min)
"$G" --headless --path . res://tests/test_runner.tscn               # bateria inteira num processo só (~10 min)
"$G" --headless --path . res://tests/test_runner.tscn -- --so=fase3 # só um trecho
"$G" --path . res://tests/screenshots.tscn                          # capturas
```

A bateria inteira tem de terminar com `0 falha(s)` antes de qualquer commit.

## Política de Clean Code (obrigatória)

Vale para todo código novo ou editado: scripts do jogo, testes e ferramentas Python.

1. **Tamanho.** Arquivos de até 200–300 linhas. Uma função deve caber numa leitura rápida e ter um objetivo só (meta: até ~40 linhas).
2. **Responsabilidade única.** Um script por responsabilidade. Nada de `class` interna agrupando várias classes num arquivo: cada classe auxiliar vai para o seu próprio `.gd` (com `class_name` ou `preload`).
3. **Nomes buscáveis.** Nomes específicos, fáceis de achar com `grep`. Proibidos nomes genéricos (`data`, `helper`, `utils`, `handle`, `temp`, `aux`) e abreviações ambíguas.
4. **Comentários de contexto.** Explique o *porquê* (regra de jogo, limitação do Godot, decisão do dono), nunca o que o código já diz. Nos `.gd`, comentários em português sem acento, como no resto do projeto.
5. **Tipagem explícita.** Tipos estáticos em parâmetros, retornos, `var` públicas, `@export` e constantes de estrutura. Evite `Variant` implícito nas bordas; use `Array[T]` e `Dictionary` tipados quando der.
6. **DRY sem abstração prematura.** Extraia comportamento ou regra que se repete de verdade; não crie camada para um caso único.
7. **TDD.** Para recurso novo ou bug: primeiro o teste na seção do domínio em `tests/secoes/` (uma seção por arquivo; seção nova entra na ordem de `tests/test_runner.gd`, que só orquestra, e o apoio comum fica em `tests/apoio/`), falhando pelo motivo esperado; depois o código mínimo; depois refatorar com os testes verdes. Refatoração pura não muda comportamento: os testes existentes são a rede de segurança.
8. **Pastas previsíveis.** Scripts organizados por domínio em subpastas de `scripts/`: `nucleo/` (fase, colisão, sprites, som, câmera), `jogador/`, `inimigos/`, `chefes/`, `cenario/` (fundo em tiles, ambiente, decoração, água, luz), `objetos/` (caixas, portas, plataformas, itens, placas), `interface/` (UI, menus, fonte, toque), `cutscenes/`, `fases/`. Partes extraídas de um script grande ficam numa subpasta com o nome dele (ex.: `scripts/jogador/player/`). Arquivo novo vai para a pasta do seu papel. Exceção: `scripts/game.gd` fica na raiz porque o autoload `Game` aponta para esse caminho no `project.godot`, que não pode ser editado; as partes dele vão para `scripts/nucleo/game/`.
   - **Ferramentas Python** (`tools/arte/`, `tools/fases/`): o script de entrada mantém caminho, nome e argumentos (só `main`, argumentos e ordem de gravação); as partes vão para o pacote `<nome>_partes/` ao lado dele (ex.: `tools/arte/objetos_partes/`, `tools/arte/revisao_32_jacare_partes/`), com `__init__.py` vazio e um módulo por responsabilidade. Quem usa um símbolo importa direto do módulo de partes (sem reexportar na entrada). A biblioteca comum é o pacote `tools/arte/pixelkit/` (`from pixelkit.canvas import Canvas`).
9. **Injeção de dependência.** Componentes auxiliares (`RefCounted`/nós filhos) recebem o que usam por parâmetro, `_init(...)`, `setup(...)` ou `@export`, em vez de buscar o autoload `Game`, a árvore ou o relógio por conta própria. O acesso ao autoload fica nas bordas (o script do nó principal).
   - **Injete só o que o módulo usa**, nunca o objeto inteiro que o criou: valores, outro módulo com tipo, ou `Callable` com nome claro (`ao_jogar_fase: Callable`). Assim tudo fica tipado e não há dependência circular. Receber `Node` genérico para chamar métodos do dono é proibido.
   - **Composição, não herança para dividir arquivo.** Herança (`extends`) só quando há relação real de "é um tipo de" (ex.: `Gaviaozinho` é um `Enemy`). Para separar um script grande, crie módulos e exponha-os como propriedades tipadas do dono; os chamadores usam o módulo direto (`Game.audio.tocar_blip()`), sem fachada de repasses.
10. **Pouco aninhamento.** *Guard clauses* e retornos antecipados; no máximo 2 níveis de aninhamento; sem `else` depois de `return`.
11. **Erros com contexto.** `push_error`/`push_warning`/`assert` dizem o que estava sendo feito, o valor recebido (quando seguro) e o esperado. Ex.: `push_error("fase sem Saida: %s (esperado um no do grupo 'saida')" % level_id)`.
12. **Formatação.** Siga o estilo do projeto: tabs, `snake_case` para funções e variáveis, `PascalCase` para classes e nós, `UPPER_SNAKE` para constantes, ordem do guia de estilo do GDScript (sinais, enums, constantes, `@export`, variáveis, `_ready`, `_process`, públicas, privadas). Python segue PEP 8.
13. **Logs estruturados.** Nada de `print` com texto concatenado no jogo: use o registrador do núcleo com evento e campos (`Registro.info("fase_concluida", {"fase": id, "tempo": t})`). Nunca registre dados pessoais nem segredos.
