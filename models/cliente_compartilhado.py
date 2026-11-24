class ClienteCompartilhado:
    """
    Modelo que representa um cliente na infraestrutura de Nuvem Compartilhada.
    """
    def __init__(self, id_cliente=0, mercado="", tipo_nuvem="", pod=0,
                 razao_social="", cpf_cnpj="", razao_social_antigos="", cod_ag="",
                 pasta_rede="", contato="", qnt_usuarios=0, origem="", telefone="", 
                 email="", sistemas="", status="", tipo_de_banco="", valor_seguro="N/A",
                 criado_por="", hora_criacao=""):
        self.id = id_cliente
        self.mercado = mercado
        self.tipo_nuvem = tipo_nuvem
        self.pod = pod
        self.razao_social = razao_social
        self.cpf_cnpj = cpf_cnpj
        self.razao_social_antigos = razao_social_antigos
        self.cod_ag = cod_ag
        self.pasta_rede = pasta_rede
        self.contato = contato
        self.qnt_usuarios = qnt_usuarios
        self.origem = origem
        self.telefone = telefone
        self.email = email
        self.sistemas = sistemas
        self.status = status
        self.tipo_de_banco = tipo_de_banco
        self.valor_seguro = valor_seguro
        
        # Novos campos de auditoria
        self.criado_por = criado_por
        self.hora_criacao = hora_criacao