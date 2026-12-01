from util.database import DatabaseConnection
from util.logger import LoggerAuditoria


class DashboardDAO:
    """
    Consolida todos os indicadores executivos (KPIs) e as movimentações diárias
    do Proton ERP diretamente do PostgreSQL.
    """

    def obter_resumo_geral(self):
        dados = {
            'dedicados_clientes': 0,
            'dedicados_servidores': 0,
            'comp_total': 0,
            'comp_ativos': 0,
            'comp_desativados': 0,
            'comp_usuarios': 0,
            'rh_total': 0,
            'rh_dedicado': 0,
            'rh_compartilhado': 0,
            'canc_total': 0,
            'canc_seguranca': 0,
            'canc_desativado_total': 0,
            'cadastros_hoje': 0,
            'cadastros_hoje_detalhe': 'Ded: 0 | Comp: 0 | RH: 0',
            'cancelamentos_hoje': 0,
            'mercados': [],
            'bancos_comp': [],
            'ultimos_cancelamentos': []
        }

        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return dados

        try:
            cursor = conexao.cursor()

            # 1. Nuvem Dedicada
            cursor.execute("SELECT COUNT(*) FROM clientes_dedicados")
            dados['dedicados_clientes'] = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM servidores_clientes_dedicados")
            dados['dedicados_servidores'] = cursor.fetchone()[0] or 0

            # 2. Nuvem Compartilhada
            cursor.execute("""
                SELECT
                    COUNT(*),
                    COUNT(*) FILTER (WHERE status ILIKE 'Ativo'),
                    COUNT(*) FILTER (WHERE status ILIKE 'Desativado' OR status ILIKE 'Inativo' OR status ILIKE 'Cancelado'),
                    COALESCE(SUM(qnt_usuarios), 0)
                FROM clientes_compartilhados
            """)
            row_comp = cursor.fetchone()
            if row_comp:
                dados['comp_total'] = row_comp[0] or 0
                dados['comp_ativos'] = row_comp[1] or 0
                dados['comp_desativados'] = row_comp[2] or 0
                dados['comp_usuarios'] = row_comp[3] or 0

            # 3. Gestão FortesRH
            cursor.execute("""
                SELECT
                    COUNT(*),
                    COUNT(*) FILTER (WHERE tipo_ambiente ILIKE 'Dedicado'),
                    COUNT(*) FILTER (WHERE tipo_ambiente ILIKE 'Compartilhado')
                FROM fortesrh
            """)
            row_rh = cursor.fetchone()
            if row_rh:
                dados['rh_total'] = row_rh[0] or 0
                dados['rh_dedicado'] = row_rh[1] or 0
                dados['rh_compartilhado'] = row_rh[2] or 0

            # 4. Clientes Cancelados (Geral)
            cursor.execute("""
                SELECT
                    COUNT(*),
                    COUNT(*) FILTER (WHERE status_cancelamento ILIKE '%Segurança%' OR status_cancelamento ILIKE '%Seguranca%'),
                    COUNT(*) FILTER (WHERE status_cancelamento ILIKE '%Total%')
                FROM clientes_cancelados
            """)
            row_canc = cursor.fetchone()
            if row_canc:
                dados['canc_total'] = row_canc[0] or 0
                dados['canc_seguranca'] = row_canc[1] or 0
                dados['canc_desativado_total'] = row_canc[2] or 0

            # 5. Cadastrados do Dia (Dedicados + Compartilhados + FortesRH)
            cursor.execute("SELECT COUNT(*) FROM clientes_dedicados WHERE data_criacao = CURRENT_DATE")
            hoje_ded = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM clientes_compartilhados WHERE data_criacao = CURRENT_DATE")
            hoje_comp = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM fortesrh WHERE data_criacao = CURRENT_DATE")
            hoje_rh = cursor.fetchone()[0] or 0

            dados['cadastros_hoje'] = hoje_ded + hoje_comp + hoje_rh
            dados['cadastros_hoje_detalhe'] = f"Ded: {hoje_ded} | Comp: {hoje_comp} | RH: {hoje_rh}"

            # 6. Cancelamentos do Dia
            cursor.execute("""
                SELECT COUNT(*)
                FROM clientes_cancelados
                WHERE data_criacao = CURRENT_DATE OR inicio_cancelamento = CURRENT_DATE
            """)
            dados['cancelamentos_hoje'] = cursor.fetchone()[0] or 0

            # 7. Distribuição por Mercado (Compartilhada)
            cursor.execute("""
                SELECT COALESCE(NULLIF(TRIM(mercado), ''), 'Não Informado') AS merc, COUNT(*)
                FROM clientes_compartilhados
                GROUP BY merc
                ORDER BY COUNT(*) DESC
            """)
            dados['mercados'] = cursor.fetchall()

            # 8. Distribuição por SGBD (Bancos Compartilhados)
            cursor.execute("""
                SELECT COALESCE(NULLIF(TRIM(sgbd), ''), 'Outros') AS banco, COUNT(*)
                FROM bancos_nuvem_compartilhada
                GROUP BY banco
                ORDER BY COUNT(*) DESC
            """)
            dados['bancos_comp'] = cursor.fetchall()

            # 9. Últimos 8 Cancelamentos Registrados (incluindo ID para permitir Detalhar)
            cursor.execute("""
                SELECT id, cliente_razao, tipo_nuvem, status_cancelamento,
                       TO_CHAR(inicio_cancelamento, 'DD/MM/YYYY'),
                       COALESCE(chamado, '-'), COALESCE(tecnico_responsavel, '-')
                FROM clientes_cancelados
                ORDER BY id DESC
                LIMIT 8
            """)
            dados['ultimos_cancelamentos'] = cursor.fetchall()

            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao carregar indicadores do Dashboard: {e}")
        finally:
            conexao.close()

        return dados

    def listar_cadastros_hoje(self):
        """
        Retorna todos os clientes cadastrados na data atual (CURRENT_DATE)
        unificando Nuvem Dedicada, Nuvem Compartilhada e FortesRH.
        """
        lista = []
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return lista

        sql = """
            SELECT
                id,
                'Nuvem Dedicada' AS modulo,
                'dedicado' AS chave_modulo,
                cliente AS nome,
                COALESCE(cnpj_cpf, '-') AS doc,
                COALESCE(ambiente, 'Dedicado') AS ambiente_info,
                COALESCE(TO_CHAR(hora_criacao, 'HH24:MI'), '--:--') AS hora,
                COALESCE(criado_por, 'Sistema') AS responsavel
            FROM clientes_dedicados
            WHERE data_criacao = CURRENT_DATE

            UNION ALL

            SELECT
                id,
                'Nuvem Compartilhada' AS modulo,
                'compartilhado' AS chave_modulo,
                razao_social AS nome,
                COALESCE(cpf_cnpj, '-') AS doc,
                COALESCE(tipo_nuvem, 'Compartilhada') AS ambiente_info,
                COALESCE(TO_CHAR(hora_criacao, 'HH24:MI'), '--:--') AS hora,
                COALESCE(criado_por, 'Sistema') AS responsavel
            FROM clientes_compartilhados
            WHERE data_criacao = CURRENT_DATE

            UNION ALL

            SELECT
                id,
                'FortesRH (' || COALESCE(tipo_ambiente, 'Geral') || ')' AS modulo,
                'fortesrh' AS chave_modulo,
                cliente AS nome,
                COALESCE(cnpj_cpf, '-') AS doc,
                COALESCE(tipo_ambiente, 'Dedicado') AS ambiente_info,
                COALESCE(TO_CHAR(hora_criacao, 'HH24:MI'), '--:--') AS hora,
                COALESCE(criado_por, 'Sistema') AS responsavel
            FROM fortesrh
            WHERE data_criacao = CURRENT_DATE

            ORDER BY hora DESC, id DESC
        """

        try:
            cursor = conexao.cursor()
            cursor.execute(sql)
            for l in cursor.fetchall():
                lista.append({
                    'id': l[0],
                    'modulo': l[1],
                    'chave_modulo': l[2],
                    'nome': l[3] or '',
                    'documento': l[4] or '-',
                    'ambiente': l[5] or '',
                    'hora': l[6] or '--:--',
                    'responsavel': l[7] or 'Sistema'
                })
            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao listar cadastros do dia: {e}")
        finally:
            conexao.close()

        return lista

    def listar_cancelamentos_hoje(self):
        """
        Retorna todos os cancelamentos registrados ou iniciados hoje (CURRENT_DATE).
        """
        lista = []
        conexao = DatabaseConnection.get_connection()
        if not conexao:
            return lista

        sql = """
            SELECT
                id,
                cliente_razao,
                COALESCE(cnpj_cpf, '-'),
                COALESCE(tipo_nuvem, '-'),
                COALESCE(status_cancelamento, '-'),
                COALESCE(chamado, '-'),
                COALESCE(tecnico_responsavel, 'Sistema'),
                COALESCE(TO_CHAR(hora_criacao, 'HH24:MI'), '--:--')
            FROM clientes_cancelados
            WHERE data_criacao = CURRENT_DATE OR inicio_cancelamento = CURRENT_DATE
            ORDER BY id DESC
        """

        try:
            cursor = conexao.cursor()
            cursor.execute(sql)
            for l in cursor.fetchall():
                lista.append({
                    'id': l[0],
                    'cliente_razao': l[1] or '',
                    'cnpj_cpf': l[2] or '-',
                    'tipo_nuvem': l[3] or '-',
                    'status_cancelamento': l[4] or '-',
                    'chamado': l[5] or '-',
                    'tecnico': l[6] or 'Sistema',
                    'hora': l[7] or '--:--'
                })
            cursor.close()
        except Exception as e:
            LoggerAuditoria.erro(f"Erro ao listar cancelamentos do dia: {e}")
        finally:
            conexao.close()

        return lista