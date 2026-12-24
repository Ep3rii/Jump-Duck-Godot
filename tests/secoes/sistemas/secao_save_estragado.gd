class_name SecaoSaveEstragado
extends RefCounted
## Arquivo que o sistema deixou vazio ou zerado (falta de energia antes de gravar o conteudo) nao pode
## passar por save valido: o ConfigFile o aceita, e o progresso sumia junto com o .bak bom.

const CAMINHO := "user://teste_estragado.cfg"
const FASES_NO_BAK := 8

var verifica: VerificacaoTeste


func _init(contexto: ContextoTeste) -> void:
	verifica = contexto.verifica


func rodar() -> void:
	print("-- save estragado: o progresso volta da copia")
	var zerado := PackedByteArray()
	zerado.resize(500)
	_volta_do_bak("arquivo de 0 byte", PackedByteArray())
	_volta_do_bak("arquivo so com zeros", zerado)
	_volta_do_bak("arquivo com erro de sintaxe", "[progress]\nunlocked=[".to_utf8_buffer())
	_cortado_em_qualquer_byte()
	_save_antigo_sem_marca()
	_provisorio_ruim_sem_o_final()
	_sem_copia_nenhuma()
	_save_apagado_nao_volta()
	_limpa()


func _volta_do_bak(caso: String, conteudo: PackedByteArray) -> void:
	_limpa()
	_grava_bom(CAMINHO + ".bak")
	_escreve(CAMINHO, conteudo)
	var progresso := _progresso_lido()
	verifica.check(progresso.unlocked_count == FASES_NO_BAK, "%s: voltam as %d fases (%d)" % [caso, FASES_NO_BAK, progresso.unlocked_count])
	progresso.salvar()
	verifica.check(_fases_em(CAMINHO) == FASES_NO_BAK and _fases_em(CAMINHO + ".bak") == FASES_NO_BAK,
		"%s: gravar de novo nao estraga a copia" % caso)


## O fim que faltou pode sumir ou virar zeros; o arquivo so vale inteiro (o ultimo byte e a quebra de linha).
func _cortado_em_qualquer_byte() -> void:
	_limpa()
	var completo := ProgressoSalvo.new(ListaFases.new())
	completo.save_path = CAMINHO
	completo.unlocked_count = FASES_NO_BAK - 1  # diferente do .bak: a leitura parcial nao se disfarca
	completo.salvar()
	var bytes := FileAccess.get_file_as_bytes(CAMINHO)
	var perdidos: Array[int] = []
	for corte in bytes.size() - 1:
		var zerado := bytes.slice(0, corte)
		zerado.resize(bytes.size())
		for estragado: PackedByteArray in [bytes.slice(0, corte), zerado]:
			_limpa()
			_grava_bom(CAMINHO + ".bak")
			_escreve(CAMINHO, estragado)
			if _progresso_lido().unlocked_count != FASES_NO_BAK:
				perdidos.append(corte)
	verifica.check(perdidos.is_empty(), "cortado em qualquer dos %d bytes: volta o .bak (perdeu em %s)" % [bytes.size(), perdidos])


func _save_antigo_sem_marca() -> void:
	_limpa()
	_grava_bom(CAMINHO)
	verifica.check(_progresso_lido().unlocked_count == FASES_NO_BAK, "save de antes das marcas continua valendo")


## A troca parou no meio com o .tmp ilegivel: o final ja tinha saido do lugar, resta o .bak.
func _provisorio_ruim_sem_o_final() -> void:
	_limpa()
	_grava_bom(CAMINHO + ".bak")
	_escreve(CAMINHO + ".tmp", PackedByteArray())
	var progresso := _progresso_lido()
	verifica.check(progresso.unlocked_count == FASES_NO_BAK, "sem o final e com o .tmp vazio, vale o .bak (%d)" % progresso.unlocked_count)


func _sem_copia_nenhuma() -> void:
	_limpa()
	_escreve(CAMINHO, PackedByteArray())
	var progresso := _progresso_lido()
	verifica.check(progresso.unlocked_count == 1 and FileAccess.file_exists(CAMINHO + ".corrompido"),
		"vazio e sem copia: jogo novo, e o estragado fica guardado")


func _save_apagado_nao_volta() -> void:
	_limpa()
	_grava_bom(CAMINHO + ".bak")
	verifica.check(_progresso_lido().unlocked_count == 1, "save apagado de proposito nao volta do .bak")


func _progresso_lido() -> ProgressoSalvo:
	var progresso := ProgressoSalvo.new(ListaFases.new())
	progresso.save_path = CAMINHO
	progresso.carregar()
	return progresso


func _grava_bom(caminho: String) -> void:
	var cfg := ConfigFile.new()
	cfg.set_value(ProgressoSalvo.SECAO, "versao", ProgressoSalvo.SAVE_VERSAO)
	cfg.set_value(ProgressoSalvo.SECAO, "unlocked", FASES_NO_BAK)
	cfg.save(caminho)


func _fases_em(caminho: String) -> int:
	var cfg := ConfigFile.new()
	cfg.load(caminho)
	return int(cfg.get_value(ProgressoSalvo.SECAO, "unlocked", 0))


func _escreve(caminho: String, conteudo: PackedByteArray) -> void:
	var arquivo := FileAccess.open(caminho, FileAccess.WRITE)
	arquivo.store_buffer(conteudo)
	arquivo.close()


func _limpa() -> void:
	for final: String in ["", ".tmp", ".bak", ".corrompido"]:
		ArquivosTeste.apagar(CAMINHO + final)
