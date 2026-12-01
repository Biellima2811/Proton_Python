from util.database import DatabaseConnection
from util.logger import LoggerAuditoria


class AuditoriaDAO:
    """
    Consulta e filtra os registos da tabela 'logs_auditoria' no PostgreSQL.
    """

    def listar_recentes(self, limite=300):
        sql = """
            SELECT
                id,
                TO_CHAR(data_hora, 'DD/MM/YYYY HH24:MI:SS') AS data_fmt,
                COALESCE(usuario_email, 'Sistema'),
                COALESCE(acao, '-'),
                COALESCE(detalhes, '')
            FROM logs_auditoria
            ORDER BY id DESC
            LIMIT %s
        """
        lista = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(sql, (limite,))
                lista = cursor.fetchall()
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f"Erro ao listar logs de auditoria: {e}")
            finally:
                conexao.close()
        return lista

    def buscar_filtrados(self, termo="", acao_filtro="TODAS", limite=300):
        condicoes = []
        parametros = []

        if termo and termo.strip():
            like = f"%{termo.strip()}%"
            condicoes.append("(usuario_email ILIKE %s OR detalhes ILIKE %s OR acao ILIKE %s)")
            parametros.extend([like, like, like])

        if acao_filtro and acao_filtro != "TODAS":
            condicoes.append("acao ILIKE %s")
            parametros.append(f"%{acao_filtro}%")

        where_sql = ("WHERE " + " AND ".join(condicoes)) if condicoes else ""

        sql = f"""
            SELECT
                id,
                TO_CHAR(data_hora, 'DD/MM/YYYY HH24:MI:SS') AS data_fmt,
                COALESCE(usuario_email, 'Sistema'),
                COALESCE(acao, '-'),
                COALESCE(detalhes, '')
            FROM logs_auditoria
            {where_sql}
            ORDER BY id DESC
            LIMIT %s
        """
        parametros.append(limite)

        lista = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(sql, tuple(parametros))
                lista = cursor.fetchall()
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f"Erro ao filtrar logs de auditoria: {e}")
            finally:
                conexao.close()
        return lista