class WebServiceDedicado:
    """
    Representa uma integração/WebService vinculada a um Cliente da Nuvem Dedicada.
    """
    def __init__(
        self,
        mercado="",
        integracao="",
        servidor_ws="",
        porta="",
        endereco_soap="",
        endereco_wsdl="",
        string_conexao_bd="",
        usuario_bd="",
        senha_bd="",
    ):
        self.mercado = mercado
        self.integracao = integracao
        self.servidor_ws = servidor_ws
        self.porta = porta
        self.endereco_soap = endereco_soap
        self.endereco_wsdl = endereco_wsdl
        self.string_conexao_bd = string_conexao_bd
        self.usuario_bd = usuario_bd
        self.senha_bd = senha_bd
