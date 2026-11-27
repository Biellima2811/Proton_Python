from datetime import datetime
from util.database import DatabaseConnection
from util.logger import LoggerAuditoria
from models.fortes_rh import FortesRH

class FortesRHDAO:

    def _montar_objeto(self, linha):
        """Converte uma linha do banco em um objeto FortesRH, evitando valores None."""
        data_formatada = ''
        if linha[13]:
            try:
                data_formatada = linha[13].strftime("%d/%m/%Y")
            except AttributeError:
                data_formatada = str(linha[13])
        return FortesRH(
            id_registro=linha[0],
            tipo_ambiente=linha[1] or "",
            cliente=linha[2] or "",
            cnpj_cpf=linha[3] or "",
            url_acesso=linha[4] or "",
            servidor_app=linha[5] or "",
            banco_dados=linha[6] or "",
            pasta_web=linha[7] or "",
            usuario_db=linha[8] or "",
            senha_db=linha[9] or "",
            load_balance=linha[10] or "",
            ip_load_balance=linha[11] or "",
            status=linha[12] or "",
            data_criacao=data_formatada,
            web_aplication=linha[14] or "",
            versao=linha[15] or "",
            criado_por=linha[16] or "",
            hora_criacao=str(linha[17]) if linha[17] else ""
        )

    def _converter_data_para_banco(self, data_str):
        """Converte 'dd/mm/yyyy' para 'yyyy-mm-dd' (formato DATE do PostgreSQL)."""
        if not data_str or not str(data_str).strip():
            return datetime.now().strftime("%Y-%m-%d")
        try:
            return datetime.strftime(data_str.strip(), "%d/%m/%Y").strftime("%Y-%m-%d")
        except ValueError:
            return data_str.strip()

    def listar_por_ambiente(self, tipo_ambiente):
        comando_sql = """
            SELECT id, tipo_ambiente, cliente, cnpj_cpf, url_acesso,
                   servidor_app, banco_dados, pasta_web, usuario_db, senha_db,
                   load_balance, ip_load_balance, status, data_criacao,
                   web_aplication, versao, criado_por, hora_criacao
            FROM fortesrh
            WHERE tipo_ambiente ILIKE %s
            ORDER BY id
        """

        lista = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(comando_sql, (tipo_ambiente,))
                for linha in cursor.fetchall():
                    lista.append(self._montar_objeto(linha))
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Ocorreu um erro ao listar FortesRH - Ambiente: {tipo_ambiente}:\nlog: {e}')
            finally:
                conexao.close()
        return lista

    def buscar_por_termo(self, termo, tipo_ambiente):
        comando_sql = """
            SELECT id, tipo_ambiente, cliente, cnpj_cpf, url_acesso,
                   servidor_app, banco_dados, pasta_web, usuario_db, senha_db,
                   load_balance, ip_load_balance, status, data_criacao,
                   web_aplication, versao, criado_por, hora_criacao
            FROM fortesrh
            WHERE tipo_ambiente ILIKE %s
              AND (cliente ILIKE %s OR cnpj_cpf ILIKE %s OR url_acesso ILIKE %s)
            ORDER BY id
        """
        lista = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                like_termo = f'%{termo}%'
                cursor.execute(comando_sql, (tipo_ambiente, like_termo, like_termo, like_termo))
                for linha in cursor.fetchall():
                    lista.append(self._montar_objeto(linha))
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(F'Ocorreu um erro na busca FortesRH - Ambiente {tipo_ambiente}:\nlog: {e}')
            finally:
                conexao.close()
        return lista

    def buscar_por_id(self, id_registro):
        comando_sql = """
            SELECT id, tipo_ambiente, cliente, cnpj_cpf, url_acesso,
                   servidor_app, banco_dados, pasta_web, usuario_db, senha_db,
                   load_balance, ip_load_balance, status, data_criacao,
                   web_aplication, versao, criado_por, hora_criacao
            FROM fortesrh
            WHERE id = %s
        """
        registro = None
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(comando_sql, (id_registro,))
                linha = cursor.fetchone()
                if linha:
                    registro = self._montar_objeto(linha)
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Ocorreu um erro ao buscar FortesRh por ID ({id_registro}):\nlog: {e}')
            finally:
                conexao.close()
        return registro

    def salvar(self, registro: FortesRH):
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            raise Exception("Falha ao conectar com o banco de dados.")

        data_sql = self._converter_data_para_banco(registro.data_criacao)

        try:
            cursor = conexao.cursor()
            if not registro.id or registro.id == 0:
                sql = """
                    INSERT INTO fortesrh (
                        tipo_ambiente, cliente, cnpj_cpf, url_acesso,
                        servidor_app, banco_dados, pasta_web, usuario_db, senha_db,
                        load_balance, ip_load_balance, status, data_criacao,
                        web_aplication, versao, criado_por
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """
                cursor.execute(sql, (
                    registro.tipo_ambiente,
                    registro.cliente,
                    registro.cnpj_cpf,
                    registro.url_acesso,
                    registro.servidor_app,
                    registro.banco_dados,
                    registro.pasta_web,
                    registro.usuario_db,
                    registro.senha_db,
                    registro.load_balance,
                    registro.ip_load_balance,
                    registro.status,
                    data_sql,
                    registro.web_aplication,
                    registro.versao,
                    registro.criado_por or "Sistema"
                ))
                registro.id = cursor.fetchone()[0]
            else:
                sql = """
                    UPDATE fortesrh SET
                        tipo_ambiente=%s, cliente=%s, cnpj_cpf=%s, url_acesso=%s,
                        servidor_app=%s, banco_dados=%s, pasta_web=%s, usuario_db=%s, senha_db=%s,
                        load_balance=%s, ip_load_balance=%s, status=%s, data_criacao=%s,
                        web_aplication=%s, versao=%s
                    WHERE id=%s
                """
                cursor.execute(sql, (
                    registro.tipo_ambiente,
                    registro.cliente,
                    registro.cnpj_cpf,
                    registro.url_acesso,
                    registro.servidor_app,
                    registro.banco_dados,
                    registro.pasta_web,
                    registro.usuario_db,
                    registro.senha_db,
                    registro.load_balance,
                    registro.ip_load_balance,
                    registro.status,
                    data_sql,
                    registro.web_aplication,
                    registro.versao,
                    registro.id
                ))

            conexao.commit()
            cursor.close()
        except Exception as e:
            conexao.rollback()
            LoggerAuditoria.erro(f"Erro ao salvar FortesRH: {e}")
            raise Exception(f"Falha ao gravar no banco. Detalhe: {e}")
        finally:
            conexao.close()

    def deletar(self, id_registro):
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute("DELETE FROM fortesrh WHERE id = %s", (id_registro,))
                conexao.commit()
                cursor.close()
            except Exception as e:
                conexao.rollback()
                LoggerAuditoria.erro(f"Erro ao deletar FortesRH ID {id_registro}: {e}")
                raise e
            finally:
                conexao.close()