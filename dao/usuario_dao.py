from util.database import DatabaseConnection
from models.usuario import Usuario
from util.logger import LoggerAuditoria
from util.seguranca import Seguranca


class UsuarioDAO:
    """
    Operações completas (CRUD, Hierarquia de Permissões e Autenticação)
    da tabela 'usuarios_sistema'.
    Suporta transparentemente bancos com coluna 'email' ou 'username'.
    """

    def _obter_coluna_login(self, cursor):
        """Deteta se a tabela usuarios_sistema utiliza 'username' ou 'email'."""
        cursor.execute("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_name = 'usuarios_sistema'
              AND column_name IN ('username', 'email')
            ORDER BY CASE WHEN column_name = 'username' THEN 1 ELSE 2 END
            LIMIT 1
        """)
        row = cursor.fetchone()
        return row[0] if row else "email"

    def _obter_operador(self, cursor, col_login, usuario_operador):
        """Busca ID e nível real no banco de quem está executando a operação."""
        termo = str(usuario_operador or "").strip()
        cursor.execute(
            f"""
            SELECT id, UPPER(COALESCE(nivel_acesso, 'TECNICO'))
            FROM usuarios_sistema
            WHERE LOWER({col_login}) = LOWER(%s)
               OR LOWER(SPLIT_PART({col_login}, '@', 1)) = LOWER(%s)
            LIMIT 1
            """,
            (termo, termo)
        )
        return cursor.fetchone()  # Retorna (id_operador, nivel_operador) ou None

    def _formatar_data(self, valor_data):
        if not valor_data:
            return ""
        try:
            return valor_data.strftime("%d/%m/%Y %H:%M")
        except AttributeError:
            return str(valor_data)

    def buscar_por_username(self, login_digitado):
        """
        Procura um utilizador pelo login (username ou email) ou prefixo antes do '@'.
        """
        conexao = DatabaseConnection.get_connection()
        if conexao is None:
            LoggerAuditoria.erro("Falha ao tentar conexão com banco de dados no login.")
            return None

        usuario_encontrado = None
        try:
            cursor = conexao.cursor()
            col_login = self._obter_coluna_login(cursor)

            sql = f"""
                SELECT id, {col_login}, senha, nivel_acesso, status, data_criacao
                FROM usuarios_sistema
                WHERE LOWER({col_login}) = LOWER(%s)
                   OR LOWER(SPLIT_PART({col_login}, '@', 1)) = LOWER(%s)
                LIMIT 1
            """
            termo = login_digitado.strip()
            cursor.execute(sql, (termo, termo))
            linha = cursor.fetchone()

            if linha:
                usuario_encontrado = Usuario(
                    id_usuario=linha[0],
                    username=linha[1] or "",
                    senha=linha[2] or "",
                    nivel_acesso=linha[3] or "TECNICO",
                    status=linha[4] or "ATIVO",
                    data_criacao=self._formatar_data(linha[5])
                )
            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao procurar utilizador '{login_digitado}': {e}")
        finally:
            conexao.close()

        return usuario_encontrado

    def listar_todos(self):
        lista = []
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return lista

        try:
            cursor = conexao.cursor()
            col_login = self._obter_coluna_login(cursor)
            sql = f"""
                SELECT id, {col_login}, senha, nivel_acesso, status, data_criacao
                FROM usuarios_sistema
                ORDER BY id
            """
            cursor.execute(sql)
            for l in cursor.fetchall():
                lista.append(Usuario(
                    id_usuario=l[0],
                    username=l[1] or "",
                    senha=l[2] or "",
                    nivel_acesso=l[3] or "TECNICO",
                    status=l[4] or "ATIVO",
                    data_criacao=self._formatar_data(l[5])
                ))
            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao listar utilizadores do sistema: {e}")
        finally:
            conexao.close()

        return lista

    def buscar_por_id(self, id_usuario):
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return None

        usuario = None
        try:
            cursor = conexao.cursor()
            col_login = self._obter_coluna_login(cursor)
            cursor.execute(
                f"SELECT id, {col_login}, senha, nivel_acesso, status, data_criacao FROM usuarios_sistema WHERE id = %s",
                (id_usuario,)
            )
            l = cursor.fetchone()
            if l:
                usuario = Usuario(
                    id_usuario=l[0],
                    username=l[1] or "",
                    senha=l[2] or "",
                    nivel_acesso=l[3] or "TECNICO",
                    status=l[4] or "ATIVO",
                    data_criacao=self._formatar_data(l[5])
                )
            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao buscar utilizador ID {id_usuario}: {e}")
        finally:
            conexao.close()

        return usuario

    def salvar(self, usuario: Usuario, nova_senha_pura="", usuario_operador="Sistema"):
        """
        Cria ou atualiza um utilizador respeitando a imunidade de contas MASTER.
        Se 'nova_senha_pura' for informada, gera hash bcrypt automaticamente.
        """
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            raise Exception("Falha ao conectar com o banco de dados.")

        try:
            cursor = conexao.cursor()
            col_login = self._obter_coluna_login(cursor)

            dados_op = self._obter_operador(cursor, col_login, usuario_operador)
            id_op = dados_op[0] if dados_op else None
            nivel_op = dados_op[1] if dados_op else "TECNICO"

            nivel_novo = str(usuario.nivel_acesso or "TECNICO").upper().strip()
            status_novo = str(usuario.status or "ATIVO").upper().strip()

            # 1. Ninguém abaixo de MASTER pode criar ou promover alguém para MASTER
            if nivel_novo == "MASTER" and nivel_op != "MASTER":
                LoggerAuditoria.registrar(
                    usuario_operador,
                    "TENTATIVA_BLOQUEADA",
                    f"Tentou definir nível MASTER para '{usuario.username}'."
                )
                raise PermissionError("Acesso Negado: apenas um MASTER pode conceder perfil MASTER.")

            if not usuario.id or usuario.id == 0:
                if not nova_senha_pura:
                    raise ValueError("A senha é obrigatória para novos utilizadores.")

                senha_hash = Seguranca.hash_senha(nova_senha_pura)
                sql = f"""
                    INSERT INTO usuarios_sistema ({col_login}, senha, nivel_acesso, status)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                """
                cursor.execute(sql, (
                    usuario.username.strip(),
                    senha_hash,
                    nivel_novo,
                    status_novo
                ))
                usuario.id = cursor.fetchone()[0]
                acao_log = "CRIAR_USUARIO"
                detalhe_log = f"Criou utilizador '{usuario.username}' (Nível: {nivel_novo}, Status: {status_novo})"
            else:
                # 2. Na edição, verifica o nível atual do utilizador alvo no banco
                cursor.execute(
                    "SELECT UPPER(COALESCE(nivel_acesso, 'TECNICO')) FROM usuarios_sistema WHERE id = %s",
                    (usuario.id,)
                )
                row_alvo = cursor.fetchone()
                nivel_alvo_atual = row_alvo[0] if row_alvo else "TECNICO"

                # Imunidade total do MASTER contra N2 e TECNICO
                if nivel_alvo_atual == "MASTER" and nivel_op != "MASTER":
                    LoggerAuditoria.registrar(
                        usuario_operador,
                        "TENTATIVA_BLOQUEADA",
                        f"Tentou alterar a conta MASTER '{usuario.username}'."
                    )
                    raise PermissionError("Acesso Negado: contas MASTER são imunes a alterações por outros perfis.")

                # Impede que o próprio MASTER rebaixe seu nível ou inative a própria conta
                if id_op is not None and id_op == usuario.id:
                    if nivel_alvo_atual == "MASTER" and nivel_novo != "MASTER":
                        raise PermissionError("Operação Bloqueada: você não pode remover seu próprio nível MASTER.")
                    if status_novo == "INATIVO":
                        raise PermissionError("Operação Bloqueada: você não pode inativar a própria conta em uso.")

                if nova_senha_pura:
                    senha_hash = Seguranca.hash_senha(nova_senha_pura)
                    sql = f"""
                        UPDATE usuarios_sistema
                        SET {col_login}=%s, senha=%s, nivel_acesso=%s, status=%s
                        WHERE id=%s
                    """
                    cursor.execute(sql, (
                        usuario.username.strip(),
                        senha_hash,
                        nivel_novo,
                        status_novo,
                        usuario.id
                    ))
                else:
                    sql = f"""
                        UPDATE usuarios_sistema
                        SET {col_login}=%s, nivel_acesso=%s, status=%s
                        WHERE id=%s
                    """
                    cursor.execute(sql, (
                        usuario.username.strip(),
                        nivel_novo,
                        status_novo,
                        usuario.id
                    ))
                acao_log = "EDITAR_USUARIO"
                detalhe_log = f"Atualizou utilizador '{usuario.username}' (Nível: {nivel_novo}, Status: {status_novo})"

            conexao.commit()
            cursor.close()
            LoggerAuditoria.registrar(usuario_operador, acao_log, detalhe_log)
        except (PermissionError, ValueError) as regra_err:
            conexao.rollback()
            raise Exception(str(regra_err))
        except Exception as e:
            conexao.rollback()
            LoggerAuditoria.erro(f"Erro ao salvar utilizador '{usuario.username}': {e}")
            raise Exception(f"Não foi possível salvar o utilizador.\nDetalhe: {e}")
        finally:
            conexao.close()

    def alterar_propria_senha(self, id_usuario, username, nova_senha_pura, origem_acao="ALTERAR_SENHA"):
        """
        Atualiza a senha pessoal do utilizador com hash bcrypt e grava definitivamente
        status = 'ATIVO' no banco (evitando repetir tela de primeiro acesso em novas builds).
        """
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            raise Exception("Falha ao conectar com o banco de dados.")

        try:
            cursor = conexao.cursor()
            # Garante que a coluna status existe e comporta 'PRIMEIRO_ACESSO' / 'ATIVO'
            cursor.execute(
                "ALTER TABLE usuarios_sistema ADD COLUMN IF NOT EXISTS status VARCHAR(30) DEFAULT 'ATIVO';"
            )
            col_login = self._obter_coluna_login(cursor)
            senha_hash = Seguranca.hash_senha(nova_senha_pura)

            cursor.execute(
                "UPDATE usuarios_sistema SET senha = %s, status = 'ATIVO' WHERE id = %s",
                (senha_hash, id_usuario)
            )
            # Fallback por username/email caso id_usuario venha nulo/0
            if cursor.rowcount == 0 and username:
                termo = str(username).strip()
                cursor.execute(
                    f"""
                    UPDATE usuarios_sistema
                    SET senha = %s, status = 'ATIVO'
                    WHERE LOWER({col_login}) = LOWER(%s)
                       OR LOWER(SPLIT_PART({col_login}, '@', 1)) = LOWER(%s)
                    """,
                    (senha_hash, termo, termo)
                )

            conexao.commit()
            cursor.close()

            detalhe = (
                "Definiu nova senha pessoal no primeiro acesso."
                if origem_acao == "PRIMEIRO_ACESSO"
                else "Alterou a própria senha de acesso."
            )
            LoggerAuditoria.registrar(username, origem_acao, detalhe)
        except Exception as e:
            conexao.rollback()
            LoggerAuditoria.erro(f"Erro ao alterar senha do utilizador ID {id_usuario}: {e}")
            raise e
        finally:
            conexao.close()

    def deletar(self, id_usuario, username_alvo="", usuario_operador="Sistema"):
        """
        Remove um utilizador respeitando a imunidade de contas MASTER e impedindo autoexclusão.
        """
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            raise Exception("Falha ao conectar com o banco de dados.")

        try:
            cursor = conexao.cursor()
            col_login = self._obter_coluna_login(cursor)
            dados_op = self._obter_operador(cursor, col_login, usuario_operador)
            id_op = dados_op[0] if dados_op else None
            nivel_op = dados_op[1] if dados_op else "TECNICO"

            if id_op is not None and id_op == id_usuario:
                raise PermissionError("Operação Bloqueada: não é permitido excluir a própria conta em uso.")

            cursor.execute(
                "SELECT UPPER(COALESCE(nivel_acesso, 'TECNICO')) FROM usuarios_sistema WHERE id = %s",
                (id_usuario,)
            )
            row_alvo = cursor.fetchone()
            if row_alvo and row_alvo[0] == "MASTER" and nivel_op != "MASTER":
                LoggerAuditoria.registrar(
                    usuario_operador,
                    "TENTATIVA_BLOQUEADA",
                    f"Tentou excluir a conta MASTER '{username_alvo}' (ID #{id_usuario})."
                )
                raise PermissionError("Acesso Negado: contas MASTER não podem ser excluídas por outros perfis.")

            cursor.execute("DELETE FROM usuarios_sistema WHERE id = %s", (id_usuario,))
            conexao.commit()
            cursor.close()
            LoggerAuditoria.registrar(
                usuario_operador,
                "EXCLUIR_USUARIO",
                f"Removeu o utilizador '{username_alvo}' (ID #{id_usuario})."
            )
        except PermissionError as perm_err:
            conexao.rollback()
            raise Exception(str(perm_err))
        except Exception as e:
            conexao.rollback()
            LoggerAuditoria.erro(f"Erro ao excluir utilizador ID {id_usuario}: {e}")
            raise e
        finally:
            conexao.close()