from ttkthemes import ThemedTk
from views.splash_view import SplashView
from views.login_view import LoginView
from util.menu_contexto import ativar_menu_contexto_global


def iniciar_sistema():
    root = ThemedTk(theme='vista')
    ativar_menu_contexto_global(root)

    def abrir_login():
        LoginView(root)

    SplashView(root, ao_concluir_callback=abrir_login)
    root.mainloop()


if __name__ == "__main__":
    iniciar_sistema()
