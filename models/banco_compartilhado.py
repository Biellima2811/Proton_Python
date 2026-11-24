class BancoCompartilhado:
    """
    Representa as informações de SGBD e acessos a banco na Nuvem Compartilhada.
    """
    def __init__(self, sgbd="", segmento="", ip_servidor="", nome_banco="", 
                 caminho_banco="", caminho_conexao="", versao="", 
                 usuario_banco="", senha_banco="", razao_social=""):
        self.sgbd = sgbd
        self.segmento = segmento
        self.ip_servidor = ip_servidor
        self.nome_banco = nome_banco
        self.caminho_banco = caminho_banco
        self.caminho_conexao = caminho_conexao
        self.versao = versao
        self.usuario_banco = usuario_banco
        self.senha_banco = senha_banco
        self.razao_social = razao_social