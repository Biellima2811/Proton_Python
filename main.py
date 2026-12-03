from util.icone_janela import configurar_appid_windows, aplicar_icone_global

# Registra a identidade do aplicativo no Windows ANTES de criar a janela Tk
configurar_appid_windows("GLAutomacoes.ProtonERP.Client.1.1")

from ttkthemes import ThemedTk
from views.splash_view import SplashView
from views.login_view import LoginView
from util.menu_contexto import ativar_menu_contexto_global


def iniciar_sistema():
    root = ThemedTk(theme='vista')
    aplicar_icone_global(root)
    ativar_menu_contexto_global(root)

    def abrir_login():
        aplicar_icone_global(root)
        LoginView(root)

    SplashView(root, ao_concluir_callback=abrir_login)
    root.mainloop()


if __name__ == "__main__":
    iniciar_sistema()
