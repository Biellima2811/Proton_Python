import os
import ctypes
import tkinter as tk
from util.caminhos import caminho_recurso


def configurar_appid_windows(app_id: str = "GLAutomacoes.ProtonERP.Desktop.1.1"):
    """
    Desvincula o processo do grupo padrão 'python.exe' / 'tk' no Windows 10/11,
    forçando a Barra de Tarefas a exibir o ícone próprio do Proton ERP em vez da pena azul!
    Deve ser chamado ANTES de instanciar a janela Tk().
    """
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
        except Exception:
            pass


def aplicar_icone_global(root: tk.Misc):
    """
    Aplica o ícone oficial (icone.ico e icone.png) na janela raiz e automaticamente
    em todas as janelas modais filhas (Toplevel) que forem abertas no sistema.
    """
    caminho_ico = caminho_recurso(os.path.join("images", "icone.ico"))
    caminho_png = caminho_recurso(os.path.join("images", "icone.png"))

    # 1. Define o .ico nativo do Windows (barra de título + barra de tarefas) com default=
    #    para que todos os Toplevel herdem automaticamente sem mostrar a pena azul!
    if os.name == "nt" and os.path.exists(caminho_ico):
        try:
            root.iconbitmap(default=caminho_ico)
        except Exception:
            try:
                root.iconbitmap(caminho_ico)
            except Exception:
                pass

    # 2. Define também iconphoto(True, ...) com referência persistente na raiz (alta nitidez e Alt+Tab)
    if os.path.exists(caminho_png):
        try:
            img_icone = tk.PhotoImage(master=root, file=caminho_png)
            root._proton_app_icon_ref = img_icone  # Impede que o Garbage Collector apague a imagem
            root.iconphoto(True, img_icone)
        except Exception:
            pass
