import socket
from util.database import DatabaseConnection
from util.logger import LoggerAuditoria


class SessaoAtivaDAO:
    """
    Gerencia presença online e telemetria de atividade em tempo real dos utilizadores.
    Regra de Visibilidade Estrita:
      - Utilizadores MASTER veem TODOS (MASTER, N2 e TECNICO).
      - Utilizadores N2 e TECNICO veem apenas N2 e TECNICO (contas MASTER são 100% invisíveis).
    """

    _TABELA_CRIADA = False
    _ESTACAO_CACHE = None

    @classmethod
    def _obter_identificacao_estacao(cls) -> str:
        if cls._ESTACAO_CACHE:
            return cls._ESTACAO_CACHE
        try:
            hostname = socket.gethostname()
            ip_local = socket.gethostbyname(hostname)
            cls._ESTACAO_CACHE = f"{hostname} ({ip_local})"[:100]
        except Exception:
            cls._ESTACAO_CACHE = "Estação Local"
        return cls._ESTACAO_CACHE

    @classmethod
    def _garantir_tabela(cls, cursor):
        if cls._TABELA_CRIADA:
            return
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessoes_ativas (
                usuario_login       VARCHAR(255) PRIMARY KEY,
                nivel_acesso        VARCHAR(50) NOT NULL,
                modulo_atual        VARCHAR(120) DEFAULT 'Dashboard (BI)',
                acao_atual          VARCHAR(300) DEFAULT 'Sessão iniciada',
                estacao_ip          VARCHAR(100) DEFAULT '',
                inicio_sessao       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ultimo_heartbeat    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        cls._TABELA_CRIADA = True

    def registrar_atividade(self, usuario_login: str, nivel_acesso: str, modulo_atual: str, acao_atual: str):
        """
        Regista ou atualiza instantaneamente o módulo e a ação que o utilizador está a realizar,
        aproveitando para limpar sessões expiradas (sem sinal há mais de 60 segundos).
        """
        if not usuario_login:
            return

        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return

        try:
            cursor = conexao.cursor()
            self._garantir_tabela(cursor)

            estacao = self._obter_identificacao_estacao()
            login_limpo = str(usuario_login).strip()
            nivel_limpo = str(nivel_acesso or "TECNICO").upper().strip()
            mod_limpo = str(modulo_atual or "Sistema").strip()[:120]
            acao_limpa = str(acao_atual or "Em atividade").strip()[:300]

            sql = """
                INSERT INTO sessoes_ativas
                    (usuario_login, nivel_acesso, modulo_atual, acao_atual, estacao_ip, inicio_sessao, ultimo_heartbeat)
                VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                ON CONFLICT (usuario_login) DO UPDATE SET
                    nivel_acesso = EXCLUDED.nivel_acesso,
                    modulo_atual = EXCLUDED.modulo_atual,
                    acao_atual = EXCLUDED.acao_atual,
                    estacao_ip = EXCLUDED.estacao_ip,
                    ultimo_heartbeat = CURRENT_TIMESTAMP;
            """
            cursor.execute(sql, (login_limpo, nivel_limpo, mod_limpo, acao_limpa, estacao))

            cursor.execute(
                "DELETE FROM sessoes_ativas WHERE ultimo_heartbeat < CURRENT_TIMESTAMP - INTERVAL '60 seconds'"
            )
            conexao.commit()
            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao atualizar presença ativa: {e}")
        finally:
            conexao.close()

    def enviar_heartbeat(self, usuario_login: str, nivel_acesso: str = "TECNICO", modulo_atual: str = "Sistema", acao_atual: str = "Ativo"):
        """Mantém a sessão viva a cada ciclo de tempo em background."""
        if not usuario_login:
            return

        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return

        try:
            cursor = conexao.cursor()
            self._garantir_tabela(cursor)

            cursor.execute(
                "UPDATE sessoes_ativas SET ultimo_heartbeat = CURRENT_TIMESTAMP WHERE usuario_login = %s",
                (str(usuario_login).strip(),)
            )
            if cursor.rowcount == 0:
                estacao = self._obter_identificacao_estacao()
                cursor.execute(
                    """
                    INSERT INTO sessoes_ativas
                        (usuario_login, nivel_acesso, modulo_atual, acao_atual, estacao_ip, inicio_sessao, ultimo_heartbeat)
                    VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    ON CONFLICT (usuario_login) DO NOTHING
                    """,
                    (
                        str(usuario_login).strip(),
                        str(nivel_acesso or "TECNICO").upper().strip(),
                        str(modulo_atual)[:120],
                        str(acao_atual)[:300],
                        estacao,
                    ),
                )

            cursor.execute(
                "DELETE FROM sessoes_ativas WHERE ultimo_heartbeat < CURRENT_TIMESTAMP - INTERVAL '60 seconds'"
            )
            conexao.commit()
            cursor.close()
        except Exception:
            pass
        finally:
            conexao.close()

    def encerrar_sessao(self, usuario_login: str):
        """Remove imediatamente o utilizador da lista de online no Logoff ou fecho do sistema."""
        if not usuario_login:
            return

        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return

        try:
            cursor = conexao.cursor()
            self._garantir_tabela(cursor)
            cursor.execute("DELETE FROM sessoes_ativas WHERE usuario_login = %s", (str(usuario_login).strip(),))
            conexao.commit()
            cursor.close()
        except Exception:
            pass
        finally:
            conexao.close()

    def listar_usuarios_ativos(self, nivel_observador: str) -> list[dict]:
        """
        Retorna os utilizadores online aplicando o filtro de invisibilidade do perfil MASTER:
          - Se nivel_observador == 'MASTER': retorna MASTER, N2 e TECNICO.
          - Se nivel_observador != 'MASTER' (N2 ou TECNICO): oculta 100% os utilizadores MASTER.
        """
        lista = []
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return lista

        eh_master = str(nivel_observador or "").upper().strip() == "MASTER"

        try:
            cursor = conexao.cursor()
            self._garantir_tabela(cursor)

            cursor.execute(
                "DELETE FROM sessoes_ativas WHERE ultimo_heartbeat < CURRENT_TIMESTAMP - INTERVAL '60 seconds'"
            )
            conexao.commit()

            filtro_sql = "" if eh_master else "WHERE UPPER(TRIM(nivel_acesso)) <> 'MASTER'"

            sql = f"""
                SELECT
                    usuario_login,
                    UPPER(TRIM(nivel_acesso)) AS perfil,
                    COALESCE(modulo_atual, '-'),
                    COALESCE(acao_atual, '-'),
                    COALESCE(estacao_ip, '-'),
                    TO_CHAR(inicio_sessao, 'HH24:MI:SS') AS entrada_fmt,
                    TO_CHAR(ultimo_heartbeat, 'HH24:MI:SS') AS sinal_fmt,
                    EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - ultimo_heartbeat))::INTEGER AS segs_atras
                FROM sessoes_ativas
                {filtro_sql}
                ORDER BY
                    CASE UPPER(TRIM(nivel_acesso))
                        WHEN 'MASTER' THEN 1
                        WHEN 'N2' THEN 2
                        ELSE 3
                    END,
                    usuario_login ASC
            """
            cursor.execute(sql)
            for row in cursor.fetchall():
                lista.append({
                    "usuario": row[0] or "",
                    "perfil": row[1] or "TECNICO",
                    "modulo": row[2] or "-",
                    "acao": row[3] or "-",
                    "estacao": row[4] or "-",
                    "inicio": row[5] or "-",
                    "ultimo_sinal": row[6] or "-",
                    "segundos_atras": max(0, int(row[7] or 0)),
                })
            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao listar utilizadores online: {e}")
        finally:
            conexao.close()

        return lista
