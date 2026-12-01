from datetime import datetime
from util.database import DatabaseConnection
from util.logger import LoggerAuditoria
from models.cliente_cancelado import ClienteCancelado


class ClienteCanceladoDAO:

    def _formatar_data_tela(self, valor_data):
        if not valor_data:
            return ""
        try:
            return valor_data.strftime("%d/%m/%Y")
        except AttributeError:
            return str(valor_data)

    def _converter_data_banco(self, data_str, permitir_nulo=True):
        if not data_str or not str(data_str).strip():
            return None if permitir_nulo else datetime.now().strftime("%Y-%m-%d")
        try:
            return datetime.strptime(data_str.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
        except ValueError:
            return data_str.strip()

    def _montar_objeto(self, l):
        return ClienteCancelado(
            id_registro=l[0],
            mercado=l[1] or "",
            tipo_nuvem=l[2] or "",
            pod=l[3] if l[3] is not None else 0,
            cliente_razao=l[4] or "",
            cnpj_cpf=l[5] or "",
            razao_social_antiga=l[6] or "",
            cod_ag=l[7] or "",
            pasta_rede=l[8] or "",
            contato=l[9] or "",
            qnt_usuarios=l[10] if l[10] is not None else 0,
            origem=l[11] or "",
            telefone=l[12] or "",
            email=l[13] or "",
            sistemas=l[14] or "",
            status=l[15] or "",
            tipo_banco=l[16] or "",
            inicio_cancelamento=self._formatar_data_tela(l[17]),
            final_cancelamento=self._formatar_data_tela(l[18]),
            chamado=l[19] or "",
            caminho_banco=l[20] or "",
            tecnico_responsavel=l[21] or "",
            status_cancelamento=l[22] or "",
            data_criacao=self._formatar_data_tela(l[23]),
            criado_por=l[24] or "",
            hora_criacao=str(l[25]) if l[25] else ""
        )

    def listar_todos(self):
        sql = """
            SELECT id, mercado, tipo_nuvem, pod, cliente_razao, cnpj_cpf,
                   razao_social_antiga, cod_ag, pasta_rede, contato, qnt_usuarios,
                   origem, telefone, email, sistemas, status, tipo_banco,
                   inicio_cancelamento, final_cancelamento, chamado, caminho_banco,
                   tecnico_responsavel, status_cancelamento, data_criacao,
                   criado_por, hora_criacao
            FROM clientes_cancelados
            ORDER BY id DESC
        """
        lista = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(sql)
                for linha in cursor.fetchall():
                    lista.append(self._montar_objeto(linha))
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f"Erro ao listar clientes cancelados: {e}")
            finally:
                conexao.close()
        return lista

    def buscar_por_termo(self, termo):
        sql = """
            SELECT id, mercado, tipo_nuvem, pod, cliente_razao, cnpj_cpf,
                   razao_social_antiga, cod_ag, pasta_rede, contato, qnt_usuarios,
                   origem, telefone, email, sistemas, status, tipo_banco,
                   inicio_cancelamento, final_cancelamento, chamado, caminho_banco,
                   tecnico_responsavel, status_cancelamento, data_criacao,
                   criado_por, hora_criacao
            FROM clientes_cancelados
            WHERE cliente_razao ILIKE %s
               OR cnpj_cpf ILIKE %s
               OR chamado ILIKE %s
               OR tecnico_responsavel ILIKE %s
            ORDER BY id DESC
        """
        lista = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                like_termo = f"%{termo}%"
                cursor.execute(sql, (like_termo, like_termo, like_termo, like_termo))
                for linha in cursor.fetchall():
                    lista.append(self._montar_objeto(linha))
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f"Erro ao buscar clientes cancelados: {e}")
            finally:
                conexao.close()
        return lista

    def buscar_por_id(self, id_registro):
        sql = """
            SELECT id, mercado, tipo_nuvem, pod, cliente_razao, cnpj_cpf,
                   razao_social_antiga, cod_ag, pasta_rede, contato, qnt_usuarios,
                   origem, telefone, email, sistemas, status, tipo_banco,
                   inicio_cancelamento, final_cancelamento, chamado, caminho_banco,
                   tecnico_responsavel, status_cancelamento, data_criacao,
                   criado_por, hora_criacao
            FROM clientes_cancelados
            WHERE id = %s
        """
        registro = None
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(sql, (id_registro,))
                linha = cursor.fetchone()
                if linha:
                    registro = self._montar_objeto(linha)
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f"Erro ao buscar cliente cancelado ID {id_registro}: {e}")
            finally:
                conexao.close()
        return registro

    def buscar_clientes_para_cancelamento(self, termo):
        """
        Busca clientes ativos em clientes_compartilhados e clientes_dedicados
        para reaproveitar os dados no formulário de cancelamento.
        """
        resultados = []
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return resultados

        like_termo = f"%{termo}%"
        try:
            cursor = conexao.cursor()

            # 1. Busca na Nuvem Compartilhada (já puxando o primeiro caminho_banco, se existir)
            sql_comp = """
                SELECT c.id, c.mercado, c.tipo_nuvem, c.pod, c.razao_social, c.cpf_cnpj,
                       c.razao_social_antigos, c.cod_ag, c.pasta_rede, c.contato,
                       c.qnt_usuarios, c.origem, c.telefone, c.email, c.sistemas,
                       c.status, c.tipo_de_banco,
                       (SELECT b.caminho_banco FROM bancos_nuvem_compartilhada b
                        WHERE b.id_cliente = c.id LIMIT 1) AS caminho_banco
                FROM clientes_compartilhados c
                WHERE c.razao_social ILIKE %s OR c.cpf_cnpj ILIKE %s
                ORDER BY c.razao_social
                LIMIT 30
            """
            cursor.execute(sql_comp, (like_termo, like_termo))
            for l in cursor.fetchall():
                resultados.append({
                    'tabela_origem': 'clientes_compartilhados',
                    'id_origem': l[0],
                    'mercado': l[1] or "",
                    'tipo_nuvem': l[2] or "Compartilhada",
                    'pod': l[3] if l[3] is not None else 0,
                    'cliente_razao': l[4] or "",
                    'cnpj_cpf': l[5] or "",
                    'razao_social_antiga': l[6] or "",
                    'cod_ag': l[7] or "",
                    'pasta_rede': l[8] or "",
                    'contato': l[9] or "",
                    'qnt_usuarios': l[10] if l[10] is not None else 0,
                    'origem': l[11] or "",
                    'telefone': l[12] or "",
                    'email': l[13] or "",
                    'sistemas': l[14] or "",
                    'status_atual': l[15] or "",
                    'tipo_banco': l[16] or "",
                    'caminho_banco': l[17] or ""
                })

            # 2. Busca na Nuvem Dedicada
            sql_ded = """
                SELECT id, cliente, cnpj_cpf, ambiente
                FROM clientes_dedicados
                WHERE cliente ILIKE %s OR cnpj_cpf ILIKE %s
                ORDER BY cliente
                LIMIT 30
            """
            cursor.execute(sql_ded, (like_termo, like_termo))
            for l in cursor.fetchall():
                resultados.append({
                    'tabela_origem': 'clientes_dedicados',
                    'id_origem': l[0],
                    'mercado': "",
                    'tipo_nuvem': l[3] or "Dedicada",
                    'pod': 0,
                    'cliente_razao': l[1] or "",
                    'cnpj_cpf': l[2] or "",
                    'razao_social_antiga': "",
                    'cod_ag': "",
                    'pasta_rede': "",
                    'contato': "",
                    'qnt_usuarios': 0,
                    'origem': "",
                    'telefone': "",
                    'email': "",
                    'sistemas': "",
                    'status_atual': "Ativo",
                    'tipo_banco': "",
                    'caminho_banco': ""
                })

            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao buscar clientes para cancelamento: {e}")
        finally:
            conexao.close()

        return resultados

    def salvar(self, registro: ClienteCancelado, id_origem=None, tabela_origem=None):
        """
        Salva o cancelamento e, se o cliente veio da base (clientes_compartilhados),
        atualiza o status dele para 'Desativado' na mesma transação.
        """
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            raise Exception("Falha ao conectar com o banco de dados.")

        dt_criacao = self._converter_data_banco(registro.data_criacao, permitir_nulo=False)
        dt_inicio = self._converter_data_banco(registro.inicio_cancelamento, permitir_nulo=True)
        dt_final = self._converter_data_banco(registro.final_cancelamento, permitir_nulo=True)

        try:
            conexao.autocommit = False
            cursor = conexao.cursor()

            if not registro.id or registro.id == 0:
                sql = """
                    INSERT INTO clientes_cancelados (
                        mercado, tipo_nuvem, pod, cliente_razao, cnpj_cpf,
                        razao_social_antiga, cod_ag, pasta_rede, contato, qnt_usuarios,
                        origem, telefone, email, sistemas, status, tipo_banco,
                        inicio_cancelamento, final_cancelamento, chamado, caminho_banco,
                        tecnico_responsavel, status_cancelamento, data_criacao, criado_por
                    ) VALUES (
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s
                    ) RETURNING id
                """
                cursor.execute(sql, (
                    registro.mercado, registro.tipo_nuvem, registro.pod, registro.cliente_razao, registro.cnpj_cpf,
                    registro.razao_social_antiga, registro.cod_ag, registro.pasta_rede, registro.contato, registro.qnt_usuarios,
                    registro.origem, registro.telefone, registro.email, registro.sistemas, registro.status, registro.tipo_banco,
                    dt_inicio, dt_final, registro.chamado, registro.caminho_banco,
                    registro.tecnico_responsavel, registro.status_cancelamento, dt_criacao, registro.criado_por or "Sistema"
                ))
                registro.id = cursor.fetchone()[0]

                # Atualiza o status do cliente na tabela de origem, se aplicável
                if id_origem and tabela_origem == 'clientes_compartilhados':
                    cursor.execute(
                        "UPDATE clientes_compartilhados SET status = %s WHERE id = %s",
                        ('Desativado', id_origem)
                    )
            else:
                sql = """
                    UPDATE clientes_cancelados SET
                        mercado=%s, tipo_nuvem=%s, pod=%s, cliente_razao=%s, cnpj_cpf=%s,
                        razao_social_antiga=%s, cod_ag=%s, pasta_rede=%s, contato=%s, qnt_usuarios=%s,
                        origem=%s, telefone=%s, email=%s, sistemas=%s, status=%s, tipo_banco=%s,
                        inicio_cancelamento=%s, final_cancelamento=%s, chamado=%s, caminho_banco=%s,
                        tecnico_responsavel=%s, status_cancelamento=%s
                    WHERE id=%s
                """
                cursor.execute(sql, (
                    registro.mercado, registro.tipo_nuvem, registro.pod, registro.cliente_razao, registro.cnpj_cpf,
                    registro.razao_social_antiga, registro.cod_ag, registro.pasta_rede, registro.contato, registro.qnt_usuarios,
                    registro.origem, registro.telefone, registro.email, registro.sistemas, registro.status, registro.tipo_banco,
                    dt_inicio, dt_final, registro.chamado, registro.caminho_banco,
                    registro.tecnico_responsavel, registro.status_cancelamento, registro.id
                ))

            conexao.commit()
            cursor.close()
        except Exception as e:
            conexao.rollback()
            LoggerAuditoria.erro(f"Erro ao salvar cliente cancelado: {e}")
            raise Exception(f"Falha ao gravar no banco. Detalhe: {e}")
        finally:
            conexao.autocommit = True
            conexao.close()

    def deletar(self, id_registro):
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute("DELETE FROM clientes_cancelados WHERE id = %s", (id_registro,))
                conexao.commit()
                cursor.close()
            except Exception as e:
                conexao.rollback()
                LoggerAuditoria.erro(f"Erro ao deletar cliente cancelado ID {id_registro}: {e}")
                raise e
            finally:
                conexao.close()