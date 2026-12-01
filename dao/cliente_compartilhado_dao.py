from util.database import DatabaseConnection
from util.logger import LoggerAuditoria
from models.cliente_compartilhado import ClienteCompartilhado

class ClienteCompartilhadoDAO:
    def listar_todos(self):
        sql = """
            SELECT id, mercado, tipo_nuvem, pod, razao_social, cpf_cnpj, 
                   razao_social_antigos, cod_ag, pasta_rede, contato, 
                   qnt_usuarios, origem, telefone, email, sistemas, status, 
                   tipo_de_banco, valor_seguro 
            FROM clientes_compartilhados ORDER BY id
        """
        clientes = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(sql)
                for linha in cursor.fetchall():
                    clientes.append(ClienteCompartilhado(
                        id_cliente=linha[0],
                        mercado=linha[1] or "",
                        tipo_nuvem=linha[2] or "",
                        pod=linha[3] if linha[3] is not None else 0,
                        razao_social=linha[4] or "",
                        cpf_cnpj=linha[5] or "",
                        razao_social_antigos=linha[6] or "",
                        cod_ag=linha[7] or "",
                        pasta_rede=linha[8] or "",
                        contato=linha[9] or "",
                        qnt_usuarios=linha[10] if linha[10] is not None else 0,
                        origem=linha[11] or "",
                        telefone=linha[12] or "",
                        email=linha[13] or "",
                        sistemas=linha[14] or "",
                        status=linha[15] or "",
                        tipo_de_banco=linha[16] or "",
                        valor_seguro=linha[17] or "N/A"
                        ))
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro ao listar clientes compartilhados: {e}')
            finally:
                conexao.close()
        return clientes

    def buscar_por_termo(self, termo):
        sql = """
            SELECT id, mercado, tipo_nuvem, pod, razao_social, cpf_cnpj, 
                   razao_social_antigos, cod_ag, pasta_rede, contato, 
                   qnt_usuarios, origem, telefone, email, sistemas, status, 
                   tipo_de_banco, valor_seguro 
            FROM clientes_compartilhados 
            WHERE razao_social ILIKE %s OR cpf_cnpj ILIKE %s 
            ORDER BY id
        """

        clientes = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                like_termo = f"%{termo}%"
                cursor.execute(sql, (like_termo, like_termo))
                for linha in cursor.fetchall():
                    clientes.append(ClienteCompartilhado(
                        id_cliente=linha[0],
                        mercado=linha[1] if [1] else "",
                        tipo_nuvem=linha[2] if [2] else "",
                        pod=linha[3] if [3] else 0,
                        razao_social=linha[4] if [4] else "",
                        cpf_cnpj=linha[5] if [5] else "",
                        razao_social_antigos=linha[6] if [6] else "",
                        cod_ag=linha[7] if [7] else "",
                        pasta_rede=linha[8] if [8] else "",
                        contato=linha[9] if [9] else "",
                        qnt_usuarios=linha[10] if [10] else 0,
                        origem=linha[11] if [11] else "",
                        telefone=linha[12] if [12] else "",
                        email=linha[13] if [13] else "",
                        sistemas=linha[14] if [14] else "",
                        status=linha[15] if [15] else "",
                        tipo_de_banco=linha[16] if [16] else "",
                        valor_seguro=linha[17] if [17] else "N/A"
                    ))
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro na busca de clientes compartilhados: {e}')
            finally:
                conexao.close()
        return clientes

    def salvar_completo(self, cliente, lista_bancos, lista_usuarios, lista_ws):
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            raise Exception("Falha ao conectar com o banco de dados.")
        try:
            conexao.autocommit = False
            cursor = conexao.cursor()
            id_cliente = getattr(cliente, 'id', 0)
            
            # --- SALVAR ABA 1 (CLIENTE) ---
            if id_cliente == 0:
                # O banco gera a hora_criacao automaticamente, nós passamos o criado_por
                sql_cliente = """
                    INSERT INTO clientes_compartilhados (
                        mercado, tipo_nuvem, pod, razao_social, cpf_cnpj, razao_social_antigos, 
                        cod_ag, pasta_rede, contato, qnt_usuarios, origem, telefone, email, sistemas, 
                        status, tipo_de_banco, valor_seguro, criado_por
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id
                """
                cursor.execute(sql_cliente, (
                    cliente.mercado, cliente.tipo_nuvem, cliente.pod, cliente.razao_social, cliente.cpf_cnpj, 
                    cliente.razao_social_antigos, cliente.cod_ag, cliente.pasta_rede, cliente.contato, 
                    cliente.qnt_usuarios, cliente.origem, cliente.telefone, getattr(cliente, 'email', ''), cliente.sistemas, 
                    cliente.status, cliente.tipo_de_banco, cliente.valor_seguro, getattr(cliente, 'criado_por', 'Sistema')
                ))
                id_cliente = cursor.fetchone()[0]
            else:
                # Na edição, não alteramos a hora_criacao nem o criado_por
                sql_cliente = """
                    UPDATE clientes_compartilhados SET 
                        mercado=%s, tipo_nuvem=%s, pod=%s, razao_social=%s, cpf_cnpj=%s, razao_social_antigos=%s, 
                        cod_ag=%s, pasta_rede=%s, contato=%s, qnt_usuarios=%s, origem=%s, telefone=%s, email=%s,
                        sistemas=%s, status=%s, tipo_de_banco=%s, valor_seguro=%s 
                    WHERE id=%s
                """
                cursor.execute(sql_cliente, (
                    cliente.mercado, cliente.tipo_nuvem, cliente.pod, cliente.razao_social, cliente.cpf_cnpj, 
                    cliente.razao_social_antigos, cliente.cod_ag, cliente.pasta_rede, cliente.contato, 
                    cliente.qnt_usuarios, cliente.origem, cliente.telefone, getattr(cliente, 'email', ''), cliente.sistemas, 
                    cliente.status, cliente.tipo_de_banco, cliente.valor_seguro, id_cliente
                ))
                
                cursor.execute("DELETE FROM bancos_nuvem_compartilhada WHERE id_cliente = %s", (id_cliente,))
                cursor.execute("DELETE FROM usuarios_nuvem_compartilhada WHERE id_cliente = %s", (id_cliente,))
                cursor.execute("DELETE FROM webservices_compartilhados WHERE id_cliente = %s", (id_cliente,))

            # --- SALVAR ABA 2 (BANCOS) ---
            if lista_bancos:
                sql_bancos = """
                    INSERT INTO bancos_nuvem_compartilhada (
                        id_cliente, sgbd, segmento, ip_servidor, nome_banco, caminho_banco, 
                        caminho_conexao, versao, usuario_banco, senha_banco, razao_social
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                dados_b = [(id_cliente, b.sgbd, b.segmento, b.ip_servidor, b.nome_banco, b.caminho_banco, b.caminho_conexao, b.versao, b.usuario_banco, b.senha_banco, b.razao_social) for b in lista_bancos]
                cursor.executemany(sql_bancos, dados_b)

            # --- SALVAR ABA 3 (UTILIZADORES) ---
            if lista_usuarios:
                sql_users = """
                    INSERT INTO usuarios_nuvem_compartilhada (id_cliente, nome_usuario, email_usuario, perfil) 
                    VALUES (%s, %s, %s, %s)
                """
                dados_u = [(id_cliente, u.nome_usuario, u.email_usuario, u.perfil) for u in lista_usuarios]
                cursor.executemany(sql_users, dados_u)

            # --- SALVAR ABA 4 (WEBSERVICES) ---
            if lista_ws:
                sql_ws = """
                    INSERT INTO webservices_compartilhados (
                        id_cliente, integracao, servidor_ws, porta, endereco_soap, endereco_wsdl, 
                        string_conexao_bd, usuario_bd, senha_bd
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                dados_w = [(id_cliente, w.integracao, w.servidor_ws, w.porta, w.endereco_soap, w.endereco_wsdl, w.string_conexao_bd, w.usuario_bd, w.senha_bd) for w in lista_ws]
                cursor.executemany(sql_ws, dados_w)

            conexao.commit()
            cursor.close()
        except Exception as e:
            conexao.rollback()
            LoggerAuditoria.erro(f'Erro na transação Compartilhados: {e}')
            raise Exception(f"Falha ao gravar no banco. Detalhe: {e}")
        finally:
            if conexao:
                conexao.autocommit = True
                conexao.close()

    def deletar(self, id_cliente):
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute("DELETE FROM clientes_compartilhados WHERE id = %s", (id_cliente,))
                conexao.commit()
                cursor.close()
            except Exception as e:
                conexao.rollback()
                LoggerAuditoria.erro(f'Erro ao deletar cliente compartilhado: {e}')
                raise e
            finally:
                conexao.close()

    def buscar_por_id(self, id_cliente):
        conexao = DatabaseConnection.get_connection()
        cliente = None
        if conexao:
            try:
                cursor = conexao.cursor()
                sql = """
                    SELECT id, mercado, tipo_nuvem, pod, razao_social, cpf_cnpj, 
                           razao_social_antigos, cod_ag, pasta_rede, contato, 
                           qnt_usuarios, origem, telefone, email, sistemas, status, 
                           tipo_de_banco, valor_seguro 
                    FROM clientes_compartilhados WHERE id = %s
                """
                cursor.execute(sql, (id_cliente,))
                l = cursor.fetchone()
                if l:
                    cliente = ClienteCompartilhado(
                        id_cliente=l[0], mercado=l[1] if l[1] else "", tipo_nuvem=l[2] if l[2] else "", 
                        pod=l[3] if l[3] else 0, razao_social=l[4] if l[4] else "", cpf_cnpj=l[5] if l[5] else "", 
                        razao_social_antigos=l[6] if l[6] else "", cod_ag=l[7] if l[7] else "", 
                        pasta_rede=l[8] if l[8] else "", contato=l[9] if l[9] else "", 
                        qnt_usuarios=l[10] if l[10] else 0, origem=l[11] if l[11] else "", 
                        telefone=l[12] if l[12] else "", email=l[13] if l[13] else "", sistemas=l[14] if l[14] else "", 
                        status=l[15] if l[15] else "", tipo_de_banco=l[16] if l[16] else "", 
                        valor_seguro=l[17] if l[17] else "N/A"
                    )
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro ao buscar por ID: {e}')
            finally:
                conexao.close()
        return cliente

    def buscar_bancos(self, id_cliente):
        sql = "SELECT sgbd, segmento, ip_servidor, nome_banco, caminho_banco, caminho_conexao, versao, usuario_banco, senha_banco, razao_social FROM bancos_nuvem_compartilhada WHERE id_cliente = %s"
        return self._buscar_auxiliares(sql, id_cliente)

    def buscar_usuarios(self, id_cliente):
        sql = "SELECT nome_usuario, email_usuario, perfil FROM usuarios_nuvem_compartilhada WHERE id_cliente = %s"
        return self._buscar_auxiliares(sql, id_cliente)

    def buscar_webservices(self, id_cliente):
        sql = "SELECT integracao, servidor_ws, porta, endereco_soap, endereco_wsdl, string_conexao_bd, usuario_bd, senha_bd FROM webservices_compartilhados WHERE id_cliente = %s"
        return self._buscar_auxiliares(sql, id_cliente)

    def _buscar_auxiliares(self, sql, id_cliente):
        lista = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(sql, (id_cliente,))
                lista = cursor.fetchall()
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro na busca auxiliar: {e}')
            finally:
                conexao.close()
        return lista

    def obter_proxima_porta_ws(self, porta_padrao=8080):
        """
        Busca a maior porta numérica cadastrada em webservices_compartilhados
        e retorna a próxima disponível (maior + 1).
        """
        sql = """
            SELECT MAX(CAST(TRIM(porta) AS INTEGER))
            FROM webservices_compartilhados
            WHERE TRIM(porta) ~ '^[0-9]+$'
        """
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(sql)
                maior_porta = cursor.fetchone()[0]
                cursor.close()
                if maior_porta is not None:
                    return maior_porta + 1
            except Exception as e:
                LoggerAuditoria.erro(f'Erro ao consultar última porta WS: {e}')
            finally:
                conexao.close()
        return porta_padrao

    def porta_ws_em_uso(self, porta, ignorar_cliente_id=None):
        """Verifica se a porta informada já está vinculada a outro cliente no banco."""
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return False

        try:
            cursor = conexao.cursor()
            if ignorar_cliente_id:
                sql = """
                    SELECT 1 FROM webservices_compartilhados
                    WHERE TRIM(porta) = %s AND id_cliente <> %s
                    LIMIT 1
                """
                cursor.execute(sql, (str(porta).strip(), ignorar_cliente_id))
            else:
                sql = "SELECT 1 FROM webservices_compartilhados WHERE TRIM(porta) = %s LIMIT 1"
                cursor.execute(sql, (str(porta).strip(),))

            existe = cursor.fetchone() is not None
            cursor.close()
            return existe
        except Exception as e:
            LoggerAuditoria.erro(f'Erro ao validar porta WS em uso: {e}')
            return False
        finally:
            conexao.close()