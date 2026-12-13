class_name ArquivosTeste
extends RefCounted
## Arquivos e fase proprios dos testes: a bateria nunca mexe no save de quem joga.

const TEST_SAVE := "user://test_save.cfg"
const TEST_SETTINGS := "user://test_settings.cfg"
## A maior parte dos testes de base usa a fase de testes (o tutorial antigo do GameMaker).
const FIXTURE := "testes/fase_teste"


static func apagar(path: String) -> void:
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
