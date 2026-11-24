class UsuarioCompartilhado:
    """
    Representa um utilizador associado a um cliente na Nuvem Compartilhada.
    """
    def __init__(self, nome_usuario="", email_usuario="", perfil=""):
        self.nome_usuario = nome_usuario
        self.email_usuario = email_usuario
        self.perfil = perfil