class_name LayoutOpcoes
extends RefCounted
## Botoes de OPCOES, em abas (pedido 2026-12-21): TELA, SOM, CONTROLES e JOGO. A fileira das abas
## vem sempre primeiro no layout (indices 0..3, campo "aba"); embaixo, as linhas da aba aberta:
## as que ajustam com esquerda/direita (campo "ajuste" = linha de Configuracoes), as teclas
## (campo "tecla") e os botoes comuns. APAGAR PROGRESSO fica na aba JOGO, longe dos ajustes.

const NOMES: Array[String] = ["TELA", "SOM", "CONTROLES", "JOGO"]
const ABA_TELA := 0
const ABA_SOM := 1
const ABA_CONTROLES := 2
const ABA_JOGO := 3

const ABAS_Y := 18
const ABA_PRIMEIRO_X := 64
const ABA_PASSO := 64
const ABA_LARGURA := 58
const LINHA_Y := 50
const LINHA_PASSO := 20
const VOLTAR_Y := 152


## Aba aberta: CONTROLES e um estado proprio do jogo ("controls"), as outras dividem "settings".
static func aba_ativa(estado: String, aba_escolhida: int) -> int:
	if estado == "controls":
		return ABA_CONTROLES
	return ABA_TELA if aba_escolhida == ABA_CONTROLES else aba_escolhida


static func estado_da_aba(aba: int) -> String:
	return "controls" if aba == ABA_CONTROLES else "settings"


## No celular nao ha janela para mudar (MODO e TAMANHO): a aba TELA fica com o TREMOR.
static func botoes(aba: int, celular := false) -> Array:
	var out := _fileira_de_abas()
	match aba:
		ABA_SOM:
			out.append_array([_ajuste(0, "MÚSICA", Configuracoes.LINHA_MUSICA),
				_ajuste(1, "SONS", Configuracoes.LINHA_SONS)])
		ABA_CONTROLES:
			out.append_array(_teclas())
			return out
		ABA_JOGO:
			if not celular:
				out.append(_ajuste(0, "TREMOR", Configuracoes.LINHA_TREMOR))
			out.append(LayoutMenus.ui_rect(LINHA_Y + 28, 150, 14, "CRÉDITOS"))
			out.append(LayoutMenus.ui_rect(LINHA_Y + 28 + LINHA_PASSO, 150, 14, "APAGAR PROGRESSO"))
		_:
			out.append_array(_linhas_da_tela(celular))
	out.append(LayoutMenus.ui_rect(VOLTAR_Y, 150, 14, "VOLTAR"))
	return out


static func _linhas_da_tela(celular: bool) -> Array:
	if celular:
		return [_ajuste(0, "TREMOR", Configuracoes.LINHA_TREMOR)]
	return [_ajuste(0, "MODO", Configuracoes.LINHA_TELA), _ajuste(1, "TAMANHO", Configuracoes.LINHA_TAMANHO)]


static func _fileira_de_abas() -> Array:
	var out := []
	for i in NOMES.size():
		out.append(LayoutMenus.ui_caixa(ABA_PRIMEIRO_X + i * ABA_PASSO, ABAS_Y, ABA_LARGURA, 14,
			NOMES[i], {"aba": i}))
	return out


static func _ajuste(ordem: int, nome: String, linha: int) -> Dictionary:
	return LayoutMenus.ui_rect(LINHA_Y + ordem * LINHA_PASSO, 220, 14, nome, {"ajuste": linha})


## Uma linha por acao (com as 2 teclas dela) e, lado a lado embaixo, PADRAO e VOLTAR.
static func _teclas() -> Array:
	var out := []
	for i in MapaTeclas.TECLAS_ACOES.size():
		var acao: String = MapaTeclas.TECLAS_ACOES[i]
		out.append(LayoutMenus.ui_rect(40 + i * 15, 236, 10, MapaTeclas.TECLAS_NOMES[acao], {"tecla": acao}))
	out.append(LayoutMenus.ui_caixa(106, VOLTAR_Y, 90, 12, "PADRÃO"))
	out.append(LayoutMenus.ui_caixa(214, VOLTAR_Y, 90, 12, "VOLTAR"))
	return out
