class WebServiceCompartilhado:
    """
    Representa uma integração/WebService para a Nuvem Compartilhada.
    """
    def __init__(self, integracao="", servidor_ws="", porta="", endereco_soap="", 
                 endereco_wsdl="", string_conexao_bd="", usuario_bd="", senha_bd=""):
        self.integracao = integracao
        self.servidor_ws = servidor_ws
        self.porta = porta
        self.endereco_soap = endereco_soap
        self.endereco_wsdl = endereco_wsdl
        self.string_conexao_bd = string_conexao_bd
        self.usuario_bd = usuario_bd
        self.senha_bd = senha_bd