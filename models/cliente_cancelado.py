class ClienteCancelado:
    """
    Modelo completo que representa um registro na tabela clientes_cancelados.
    """
    def __init__(
        self,
        id_registro=0,
        mercado="",
        tipo_nuvem="",
        pod=0,
        cliente_razao="",
        cnpj_cpf="",
        razao_social_antiga="",
        cod_ag="",
        pasta_rede="",
        contato="",
        qnt_usuarios=0,
        origem="",
        telefone="",
        email="",
        sistemas="",
        status="",
        tipo_banco="",
        inicio_cancelamento="",
        final_cancelamento="",
        chamado="",
        caminho_banco="",
        tecnico_responsavel="",
        status_cancelamento="",
        data_criacao="",
        criado_por="",
        hora_criacao=""
    ):
        self.id = id_registro
        self.mercado = mercado
        self.tipo_nuvem = tipo_nuvem
        self.pod = pod
        self.cliente_razao = cliente_razao
        self.cnpj_cpf = cnpj_cpf
        self.razao_social_antiga = razao_social_antiga
        self.cod_ag = cod_ag
        self.pasta_rede = pasta_rede
        self.contato = contato
        self.qnt_usuarios = qnt_usuarios
        self.origem = origem
        self.telefone = telefone
        self.email = email
        self.sistemas = sistemas
        self.status = status
        self.tipo_banco = tipo_banco
        self.inicio_cancelamento = inicio_cancelamento
        self.final_cancelamento = final_cancelamento
        self.chamado = chamado
        self.caminho_banco = caminho_banco
        self.tecnico_responsavel = tecnico_responsavel
        self.status_cancelamento = status_cancelamento
        self.data_criacao = data_criacao
        self.criado_por = criado_por
        self.hora_criacao = hora_criacao