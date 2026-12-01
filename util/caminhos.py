import os
import sys


def pasta_executavel() -> str:
    """Pasta onde está o Proton.exe (ou a raiz do projeto em modo dev). Ideal para arquivos graváveis."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def caminho_gravavel(nome_arquivo: str) -> str:
    """Retorna o caminho absoluto ao lado do executável (config_banco.properties, logs, ultimo_acesso.txt)."""
    return os.path.join(pasta_executavel(), nome_arquivo)


def caminho_recurso(caminho_relativo: str) -> str:
    """Retorna o caminho de recursos empacotados (ex: images/icone.png) compatível com PyInstaller --onedir."""
    if getattr(sys, 'frozen', False):
        base_interna = getattr(sys, '_MEIPASS', pasta_executavel())
        candidato = os.path.join(base_interna, caminho_relativo)
        if os.path.exists(candidato):
            return candidato
    return os.path.join(pasta_executavel(), caminho_relativo)