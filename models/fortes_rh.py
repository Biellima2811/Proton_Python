class FortesRH:
    """
    Modelo que representa um registro na tabela fortesrh
    (suporta os ambientes 'Dedicado' e 'Compartilhado').
    """
    def __init__(
        self,
        id_registro=0,
        tipo_ambiente="",
        cliente="",
        cnpj_cpf="",
        url_acesso="",
        servidor_app="",
        banco_dados="",
        pasta_web="",
        usuario_db="",
        senha_db="",
        load_balance="",
        ip_load_balance="",
        status="",
        data_criacao="",
        web_aplication="",
        versao="",
        criado_por="",
        hora_criacao=""
    ):
        self.id = id_registro
        self.tipo_ambiente = tipo_ambiente
        self.cliente = cliente
        self.cnpj_cpf = cnpj_cpf
        self.url_acesso = url_acesso
        self.servidor_app = servidor_app
        self.banco_dados = banco_dados
        self.pasta_web = pasta_web
        self.usuario_db = usuario_db
        self.senha_db = senha_db
        self.load_balance = load_balance
        self.ip_load_balance = ip_load_balance
        self.status = status
        self.data_criacao = data_criacao
        self.web_aplication = web_aplication
        self.versao = versao
        self.criado_por = criado_por
        self.hora_criacao = hora_criacao