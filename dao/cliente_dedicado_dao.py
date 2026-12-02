from util.database import DatabaseConnection
from util.logger import LoggerAuditoria
from models.cliente_dedicado import ClienteDedicado


class ClienteDedicadoDAO:
    _ESTRUTURA_WS_GARANTIDA = False

    @classmethod
    def _garantir_estrutura_ws(cls, cursor):
        if cls._ESTRUTURA_WS_GARANTIDA:
            return
        cursor.execute("""
            ALTER TABLE servidores_clientes_dedicados
            ADD COLUMN IF NOT EXISTS porta VARCHAR(20) DEFAULT '';

            CREATE TABLE IF NOT EXISTS webservices_dedicados (
                id                  SERIAL PRIMARY KEY,
                id_cliente          INTEGER NOT NULL
                                    REFERENCES clientes_dedicados(id) ON DELETE CASCADE,
                mercado             VARCHAR(100),
                integracao          VARCHAR(150),
                servidor_ws         VARCHAR(100),
                porta               VARCHAR(20),
                endereco_soap       VARCHAR(500),
                endereco_wsdl       VARCHAR(500),
                string_conexao_bd   VARCHAR(500),
                usuario_bd          VARCHAR(100),
                senha_bd            VARCHAR(150)
            );

            CREATE INDEX IF NOT EXISTS idx_webservices_dedicados_cliente
                ON webservices_dedicados(id_cliente);
        """)
        cls._ESTRUTURA_WS_GARANTIDA = True

    def listar_todos(self):
        sql = "SELECT id, cliente, cnpj_cpf, qnt_de_servs, ad, ambiente, vpn FROM clientes_dedicados ORDER BY id"
        clientes = []
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                cursor.execute(sql)
                for linha in cursor.fetchall():
                    clientes.append(ClienteDedicado(
                        id_cliente=linha[0],
                        cliente=linha[1] or "",
                        cnpj_cpf=linha[2] or "",
                        qnt_de_servs=linha[3] if linha[3] is not None else 0,
                        ad=linha[4] or "",
                        ambiente=linha[5] or "",
                        vpn=bool(linha[6])
                    ))
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro ao listar clientes dedicados: {e}')
            finally:
                conexao.close()
        return clientes

    def buscar_por_termo(self, termo):
        sql = """
            SELECT id, cliente, cnpj_cpf, qnt_de_servs, ad, ambiente, vpn
            FROM clientes_dedicados
            WHERE cliente ILIKE %s OR cnpj_cpf ILIKE %s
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
                    clientes.append(ClienteDedicado(
                        id_cliente=linha[0],
                        cliente=linha[1] or "",
                        cnpj_cpf=linha[2] or "",
                        qnt_de_servs=linha[3] if linha[3] is not None else 0,
                        ad=linha[4] or "",
                        ambiente=linha[5] or "",
                        vpn=bool(linha[6])
                    ))
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro na busca de clientes dedicados: {e}')
            finally:
                conexao.close()
        return clientes

    def salvar_com_servidores(self, cliente, lista_servidores, lista_ws=None):
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            raise Exception("Falha ao conectar com o banco de dados.")
        try:
            conexao.autocommit = False
            cursor = conexao.cursor()
            self._garantir_estrutura_ws(cursor)

            id_cliente = getattr(cliente, 'id', 0)

            if not id_cliente or id_cliente == 0:
                sql_cliente = """
                    INSERT INTO clientes_dedicados (cliente, cnpj_cpf, qnt_de_servs, ad, ambiente, vpn, sgbd, criado_por)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id
                """
                cursor.execute(sql_cliente, (
                    cliente.cliente,
                    cliente.cnpj_cpf,
                    cliente.qnt_de_servs,
                    cliente.ad,
                    cliente.ambiente,
                    cliente.vpn,
                    getattr(cliente, 'sgbd', ''),
                    getattr(cliente, 'criado_por', 'Sistema')
                ))
                id_cliente = cursor.fetchone()[0]
            else:
                sql_cliente = """
                    UPDATE clientes_dedicados
                    SET cliente=%s, cnpj_cpf=%s, qnt_de_servs=%s, ad=%s, ambiente=%s, vpn=%s, sgbd=%s
                    WHERE id=%s
                """
                cursor.execute(sql_cliente, (
                    cliente.cliente,
                    cliente.cnpj_cpf,
                    cliente.qnt_de_servs,
                    cliente.ad,
                    cliente.ambiente,
                    cliente.vpn,
                    getattr(cliente, 'sgbd', ''),
                    id_cliente
                ))
                cursor.execute("DELETE FROM servidores_clientes_dedicados WHERE cliente_id = %s", (id_cliente,))
                cursor.execute("DELETE FROM bancos_dedicados WHERE id_cliente = %s", (id_cliente,))
                cursor.execute("DELETE FROM webservices_dedicados WHERE id_cliente = %s", (id_cliente,))

            if lista_servidores:
                sql_servidor = """
                    INSERT INTO servidores_clientes_dedicados
                        (cliente_id, tipo_servidor, hostname, ip_privado, ip_publico, porta, usuario, senha)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                dados_servidores = [
                    (
                        id_cliente,
                        serv.tipo,
                        serv.hostname,
                        serv.ip_privado,
                        serv.ip_publico,
                        getattr(serv, 'porta', ''),
                        serv.usuario,
                        serv.senha
                    )
                    for serv in lista_servidores
                ]
                cursor.executemany(sql_servidor, dados_servidores)

            if hasattr(cliente, 'sgbd') and cliente.sgbd:
                sql_banco = """
                    INSERT INTO bancos_dedicados (id_cliente, sgbd, hqbird, versao, usuario_banco, senha_banco)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql_banco, (
                    id_cliente,
                    cliente.sgbd,
                    getattr(cliente, 'sgbd_hqbird', 'Não'),
                    getattr(cliente, 'sgbd_versao', ''),
                    getattr(cliente, 'sgbd_user', ''),
                    getattr(cliente, 'sgbd_senha', '')
                ))

            if lista_ws:
                sql_ws = """
                    INSERT INTO webservices_dedicados (
                        id_cliente, mercado, integracao, servidor_ws, porta,
                        endereco_soap, endereco_wsdl, string_conexao_bd, usuario_bd, senha_bd
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                dados_ws = [
                    (
                        id_cliente,
                        getattr(w, 'mercado', ''),
                        w.integracao,
                        w.servidor_ws,
                        w.porta,
                        w.endereco_soap,
                        w.endereco_wsdl,
                        w.string_conexao_bd,
                        w.usuario_bd,
                        w.senha_bd
                    )
                    for w in lista_ws
                ]
                cursor.executemany(sql_ws, dados_ws)

            conexao.commit()
            cursor.close()
        except Exception as e:
            conexao.rollback()
            LoggerAuditoria.erro(f'Erro na transação de salvar cliente dedicado: {e}')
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
                cursor.execute("DELETE FROM clientes_dedicados WHERE id = %s", (id_cliente,))
                conexao.commit()
                cursor.close()
            except Exception as e:
                conexao.rollback()
                LoggerAuditoria.erro(f'Erro ao deletar cliente dedicado: {e}')
                raise e
            finally:
                conexao.close()

    def buscar_por_id(self, id_cliente):
        conexao = DatabaseConnection.get_connection()
        cliente_dados = None
        if conexao:
            try:
                cursor = conexao.cursor()
                sql = """
                    SELECT c.id, c.cliente, c.cnpj_cpf, c.qnt_de_servs, c.ad, c.ambiente, c.vpn,
                           COALESCE(NULLIF(b.sgbd, ''), c.sgbd) AS sgbd_final,
                           b.versao, b.usuario_banco, b.senha_banco, b.hqbird
                    FROM clientes_dedicados c
                    LEFT JOIN bancos_dedicados b ON c.id = b.id_cliente
                    WHERE c.id = %s
                    ORDER BY b.id ASC
                    LIMIT 1
                """
                cursor.execute(sql, (id_cliente,))
                linha = cursor.fetchone()
                if linha:
                    cliente_dados = {
                        'id': linha[0],
                        'nome': linha[1] or "",
                        'cnpj_cpf': linha[2] or "",
                        'qnt_servs': linha[3] if linha[3] is not None else 0,
                        'ad': linha[4] or "",
                        'ambiente': linha[5] or "",
                        'vpn': bool(linha[6]),
                        'sgbd': linha[7] or "",
                        'versao': linha[8] or "",
                        'usuario_banco': linha[9] or "",
                        'senha_banco': linha[10] or "",
                        'hqbird': linha[11] or "Não"
                    }
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro ao buscar cliente dedicado por ID: {e}')
            finally:
                conexao.close()
        return cliente_dados

    def buscar_servidores(self, id_cliente):
        conexao = DatabaseConnection.get_connection()
        servidores = []
        if conexao:
            try:
                cursor = conexao.cursor()
                self._garantir_estrutura_ws(cursor)
                conexao.commit()
                cursor.execute(
                    "SELECT tipo_servidor, hostname, ip_privado, ip_publico, porta, usuario, senha "
                    "FROM servidores_clientes_dedicados WHERE cliente_id = %s ORDER BY id",
                    (id_cliente,)
                )
                for l in cursor.fetchall():
                    servidores.append({
                        'tipo': l[0] or "",
                        'hostname': l[1] or "",
                        'ip_privado': l[2] or "",
                        'ip_publico': l[3] or "",
                        'porta': l[4] or "",
                        'usuario': l[5] or "",
                        'senha': l[6] or ""
                    })
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro ao buscar servidores dedicados: {e}')
            finally:
                conexao.close()
        return servidores

    def buscar_webservices(self, id_cliente):
        conexao = DatabaseConnection.get_connection()
        lista = []
        if conexao:
            try:
                cursor = conexao.cursor()
                self._garantir_estrutura_ws(cursor)
                conexao.commit()
                sql = """
                    SELECT mercado, integracao, servidor_ws, porta,
                           endereco_soap, endereco_wsdl, string_conexao_bd,
                           usuario_bd, senha_bd
                    FROM webservices_dedicados
                    WHERE id_cliente = %s
                    ORDER BY id
                """
                cursor.execute(sql, (id_cliente,))
                lista = cursor.fetchall()
                cursor.close()
            except Exception as e:
                LoggerAuditoria.erro(f'Erro ao buscar webservices dedicados: {e}')
            finally:
                conexao.close()
        return lista

    def obter_proxima_porta_ws(self, servidor_ws="", porta_padrao=1024):
        """
        Sugere a próxima porta disponível para WebService Dedicado.
        Se 'servidor_ws' for informado, busca a maior porta naquele IP específico;
        caso não haja registros nesse IP, sugere 1024 (padrão dos dedicados).
        """
        conexao = DatabaseConnection.get_connection()
        if conexao:
            try:
                cursor = conexao.cursor()
                self._garantir_estrutura_ws(cursor)
                conexao.commit()
                serv = str(servidor_ws or "").strip()
                if serv:
                    sql = """
                        SELECT MAX(CAST(TRIM(porta) AS INTEGER))
                        FROM webservices_dedicados
                        WHERE TRIM(servidor_ws) = %s
                          AND TRIM(porta) ~ '^[0-9]+$'
                          AND CAST(TRIM(porta) AS INTEGER) >= 1000
                    """
                    cursor.execute(sql, (serv,))
                else:
                    return porta_padrao

                maior = cursor.fetchone()[0]
                cursor.close()
                if maior is not None:
                    return maior + 1
            except Exception as e:
                LoggerAuditoria.erro(f'Erro ao obter próxima porta WS dedicado: {e}')
            finally:
                conexao.close()
        return porta_padrao

    def porta_ws_em_uso(self, servidor_ws, porta, ignorar_cliente_id=None):
        """
        Verifica conflito de porta no MESMO IP de servidor dedicado (exceto porta 80 CGI/IIS).
        """
        serv = str(servidor_ws or "").strip()
        prt = str(porta or "").strip()
        if not serv or not prt or prt == "80":
            return False

        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return False

        try:
            cursor = conexao.cursor()
            self._garantir_estrutura_ws(cursor)
            conexao.commit()
            if ignorar_cliente_id:
                sql = """
                    SELECT 1 FROM webservices_dedicados
                    WHERE TRIM(servidor_ws) = %s
                      AND TRIM(porta) = %s
                      AND id_cliente <> %s
                    LIMIT 1
                """
                cursor.execute(sql, (serv, prt, ignorar_cliente_id))
            else:
                sql = """
                    SELECT 1 FROM webservices_dedicados
                    WHERE TRIM(servidor_ws) = %s
                      AND TRIM(porta) = %s
                    LIMIT 1
                """
                cursor.execute(sql, (serv, prt))

            em_uso = cursor.fetchone() is not None
            cursor.close()
            return em_uso
        except Exception as e:
            LoggerAuditoria.erro(f'Erro ao validar porta WS dedicado: {e}')
            return False
        finally:
            conexao.close()
