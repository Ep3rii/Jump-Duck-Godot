class_name ArquivoCfg
extends RefCounted
## Leitura e gravacao seguras de ConfigFile (save do progresso e configuracoes).
## Grava num .tmp e so depois troca pelo arquivo final, guardando o antigo em .bak: um jogo
## fechado no meio da gravacao nunca deixa o jogador sem save.


## Grava sem risco de perder o arquivo: primeiro em <caminho>.tmp e, se deu certo, troca pelo
## arquivo final (o antigo fica copiado em <caminho>.bak).
static func gravar(cfg: ConfigFile, path: String) -> void:
	var provisorio := path + ".tmp"
	var err := cfg.save(provisorio)
	if err != OK:
		Registro.aviso("cfg_nao_gravado", {"arquivo": path, "erro": err, "esperado": OK})
		return
	var final_abs := ProjectSettings.globalize_path(path)
	if FileAccess.file_exists(path):
		_tirar_antigo_do_caminho(path, final_abs)
	err = DirAccess.rename_absolute(ProjectSettings.globalize_path(provisorio), final_abs)
	if err != OK:
		Registro.aviso("cfg_nao_trocado", {"arquivo": path, "erro": err, "esperado": OK})


## Le um ConfigFile. Arquivo estragado: tenta o .tmp e o .bak; se nada servir, guarda uma copia
## do estragado em <caminho>.corrompido (antes de qualquer gravacao por cima).
## Sem o arquivo, so um .tmp prova que a troca parou no meio; sozinho, o .bak nao ressuscita save apagado.
static func carregar(cfg: ConfigFile, path: String) -> int:
	var err := _ler(cfg, path)
	if err == OK:
		return OK
	if _carregar_reserva(cfg, path, err):
		return OK
	cfg.clear()
	if err != ERR_FILE_NOT_FOUND and FileAccess.file_exists(path):
		var abs_path := ProjectSettings.globalize_path(path)
		DirAccess.copy_absolute(abs_path, abs_path + ".corrompido")
		Registro.aviso("cfg_corrompido", {"arquivo": path, "erro": err,
			"copia": path + ".corrompido"})
	return err


## O ConfigFile aceita um arquivo vazio ou so de zeros (o que resta quando falta energia antes de o
## sistema gravar o conteudo). Nada do jogo grava sem secao nenhuma: esse arquivo esta estragado.
static func _ler(cfg: ConfigFile, path: String) -> int:
	cfg.clear()
	var err := cfg.load(path)
	if err != OK:
		return err
	return ERR_FILE_CORRUPT if cfg.get_sections().is_empty() else OK


## No Windows o rename por cima de um arquivo existente pode falhar: guarda e remove antes
## (o .bak so recebe um arquivo que ainda se le; um estragado nao apaga o .bak bom).
static func _tirar_antigo_do_caminho(path: String, final_abs: String) -> void:
	if _ler(ConfigFile.new(), path) == OK:
		DirAccess.copy_absolute(final_abs, final_abs + ".bak")
	DirAccess.remove_absolute(final_abs)


static func _carregar_reserva(cfg: ConfigFile, path: String, err: int) -> bool:
	var provisorio := path + ".tmp"
	var reservas: Array[String] = [provisorio]
	if err != ERR_FILE_NOT_FOUND or FileAccess.file_exists(provisorio):
		reservas.append(path + ".bak")
	for reserva: String in reservas:
		if not FileAccess.file_exists(reserva):
			continue
		if _ler(cfg, reserva) == OK:
			Registro.aviso("cfg_recuperado", {"arquivo": path, "erro": err, "de": reserva})
			return true
	return false
