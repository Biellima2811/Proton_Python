import os
import re
import sys
import zipfile
import unicodedata
import warnings
from datetime import datetime, date

import openpyxl
from psycopg2.extras import execute_values

from util.database import DatabaseConnection

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")


# ==============================================================================
# CONFIGURAÇÃO DOS ARQUIVOS DE ORIGEM
# ==============================================================================
ARQUIVO_DEDICADOS = "Gestão Geral - Clientes dedicados (SKYONE).xlsx"
ARQUIVO_COMPARTILHADOS = "Gestão Geral de Clientes Nuvem Compartilhado.xlsx"
ARQUIVO_WEBSERVICES = "Mapa de integração Webservice.xlsx"

# Prefixos conhecidos da infraestrutura Fortes / Skyone / OCI para restaurar IPs
# que o Excel transformou em números inteiros/floats sem pontos.
PREFIXOS_IP_CONHECIDOS = [
    ("100100104", "10.100.104."),
    ("10100", "10.100."),
    ("10110", "10.110."),
    ("10117", "10.117."),
    ("10132", "10.132."),
    ("129148", "129.148."),
    ("129151", "129.151."),
    ("129159", "129.159."),
    ("132226", "132.226."),
    ("13465", "134.65."),
    ("136248", "136.248."),
    ("137131", "137.131."),
    ("1382", "138.2."),
    ("140238", "140.238."),
    ("14422", "144.22."),
    ("146235", "146.235."),
    ("14715", "147.15."),
    ("150230", "150.230."),
    ("15267", "152.67."),
    ("15270", "152.70."),
    ("159112", "159.112."),
    ("163176", "163.176."),
    ("164152", "164.152."),
    ("167234", "167.234."),
    ("168138", "168.138."),
    ("16875", "168.75."),
    ("17231", "172.31."),
    ("193123", "193.123."),
    ("64181", "64.181."),
]


# ==============================================================================
# FUNÇÕES DE HIGIENIZAÇÃO E NORMALIZAÇÃO DE DADOS
# ==============================================================================
def limpar_texto(val, limite=None, padrao=""):
    if val is None:
        return padrao
    if isinstance(val, float):
        if val.is_integer():
            s = str(int(val))
        else:
            s = str(val)
    else:
        s = str(val)

    s = s.replace("\t", " ").replace("\r", " ").replace("\n", " ").strip()
    if s.endswith(".0") and s[:-2].isdigit():
        s = s[:-2]
    if s.upper() in ("NONE", "NULL", "NAN", "#N/A", "#REF!", "#VALUE!"):
        return padrao
    if limite and len(s) > limite:
        s = s[:limite]
    return s


def chave_nome(nome: str) -> str:
    """Gera chave canônica sem acentos ou pontuação para cruzamento entre abas."""
    if not nome:
        return ""
    s = limpar_texto(nome)
    # Remove sufixos operacionais comuns para melhorar vínculo entre planilhas
    s = re.sub(r"\(\s*DESATIVAD[OA].*?\)", "", s, flags=re.IGNORECASE)
    s = unicodedata.normalize("NFKD", s).encode("ASCII", "ignore").decode("ASCII")
    s = re.sub(r"[^A-Z0-9 ]+", " ", s.upper())
    s = re.sub(r"\s+", " ", s).strip()
    return s


def limpar_documento(val) -> tuple[str, str]:
    """
    Retorna (documento_formatado_para_exibicao, apenas_digitos_para_chave).
    Corrige floats do Excel e zeros à esquerda perdidos em CPF/CNPJ.
    """
    if val is None:
        return "", ""
    if isinstance(val, float):
        bruto = str(int(round(val)))
    else:
        bruto = str(val).strip()
        if bruto.endswith(".0") and bruto[:-2].isdigit():
            bruto = bruto[:-2]

    bruto = bruto.replace("\t", "").strip()
    digitos = re.sub(r"\D", "", bruto)

    if not digitos:
        return "", ""

    # Se parece um IP+Porta colado por engano na coluna CNPJ (ex: 16813815611750491), ignora como doc
    if len(digitos) > 14:
        return bruto[:50], ""

    # Se veio apenas números (Excel comeu pontuação e zero à esquerda)
    if bruto.isdigit():
        if len(digitos) <= 11:
            d = digitos.zfill(11)
            fmt = f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"
            return fmt, d
        else:
            d = digitos.zfill(14)
            fmt = f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}"
            return fmt, d

    # Se já veio pontuado, normaliza a chave de dígitos com zero à esquerda
    if "/" in bruto and len(digitos) < 14:
        digitos = digitos.zfill(14)
    elif "-" in bruto and "/" not in bruto and len(digitos) < 11:
        digitos = digitos.zfill(11)

    return bruto[:50], digitos


def limpar_inteiro(val, padrao=0) -> int:
    if val is None:
        return padrao
    try:
        if isinstance(val, (int, float)):
            return int(round(val))
        s = re.sub(r"[^\d-]", "", str(val).split(".")[0])
        return int(s) if s else padrao
    except Exception:
        return padrao


def limpar_booleano(val) -> bool:
    if isinstance(val, bool):
        return val
    s = limpar_texto(val).upper()
    return s in ("TRUE", "SIM", "S", "1", "YES", "ATIVO")


def limpar_sim_nao(val, padrao="Não") -> str:
    if val is None or str(val).strip() == "":
        return padrao
    return "Sim" if limpar_booleano(val) else "Não"


def limpar_data(val, padrao=None):
    """Converte datas do Excel/strings para date do Python, ignorando seriais corrompidos."""
    if val is None:
        return padrao
    if isinstance(val, datetime):
        return val.date() if 1990 <= val.year <= 2035 else padrao
    if isinstance(val, date):
        return val if 1990 <= val.year <= 2035 else padrao

    s = limpar_texto(val)
    if not s:
        return padrao

    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y"):
        try:
            dt = datetime.strptime(s[:19], fmt).date()
            if 1990 <= dt.year <= 2035:
                return dt
        except ValueError:
            continue
    return padrao


def restaurar_ip(val) -> str:
    """Restaura IPs que o Excel salvou sem pontos (ex: 10100104137.0 -> 10.100.104.137)."""
    s = limpar_texto(val, limite=150)
    if not s:
        return ""

    if s == "10010010419":
        return "10.100.104.19"

    if s.isdigit() and 8 <= len(s) <= 12:
        for pref_num, pref_dot in PREFIXOS_IP_CONHECIDOS:
            if s.startswith(pref_num):
                resto = s[len(pref_num):]
                candidatos = []
                for corte in range(1, len(resto)):
                    o3, o4 = resto[:corte], resto[corte:]
                    if (len(o3) > 1 and o3.startswith("0")) or (len(o4) > 1 and o4.startswith("0")):
                        continue
                    if 0 <= int(o3) <= 255 and 0 <= int(o4) <= 255:
                        candidatos.append((o3, o4))
                if len(candidatos) == 1:
                    return f"{pref_dot}{candidatos[0][0]}.{candidatos[0][1]}"
                elif len(candidatos) > 1:
                    pref_3 = [c for c in candidatos if len(c[0]) == 3]
                    escolhido = pref_3[0] if pref_3 else candidatos[0]
                    return f"{pref_dot}{escolhido[0]}.{escolhido[1]}"
    return s


def separar_ip_e_porta(val) -> tuple[str, str]:
    """Separa '64.181.163.165:50491' em ('64.181.163.165', '50491')."""
    s = limpar_texto(val, limite=150)
    if not s:
        return "", ""
    if ":" in s and not s.upper().startswith(("C:", "D:", "E:", "HTTP")):
        partes = s.split(":", 1)
        ip = restaurar_ip(partes[0].strip())
        porta = partes[1].strip()[:20]
        return ip, porta
    return restaurar_ip(s), ""


def interpretar_conexao_compartilhada(servidor_raw, conexao_raw, sgbd_raw):
    """
    Extrai (sgbd_norm, ip_servidor, nome_banco, caminho_banco, caminho_conexao)
    a partir das colunas SERVIDOR, CONEXÃO e SGBD da Nuvem Compartilhada.
    """
    sgbd = limpar_texto(sgbd_raw, 50)
    if sgbd.upper() in ("FB", "FIREBIRD"):
        sgbd = "Firebird"
    elif sgbd.upper() in ("SQL", "MSSQL", "SQL SERVER"):
        sgbd = "MSSQL"

    ip_serv = restaurar_ip(servidor_raw)
    conexao = limpar_texto(conexao_raw, 255)

    caminho_banco = conexao
    nome_banco = ""

    if conexao:
        # Ex: "10.100.105.80:CSA_AC_047" ou "10.100.104.19/3050:D:\BDS\..."
        m_ip = re.match(r"^((?:\d{1,3}\.){3}\d{1,3}(?:/\d+)?)\s*:\s*(.+)$", conexao)
        if m_ip:
            ip_extraido = m_ip.group(1).split("/")[0]
            if not ip_serv:
                ip_serv = ip_extraido
            caminho_banco = m_ip.group(2).strip()

        # Extrai nome amigável do banco (.FDB ou nome da base SQL)
        base = caminho_banco.replace("/", "\\").split("\\")[-1]
        if base.upper().endswith(".FDB") or base.upper().endswith(".GDB"):
            nome_banco = base[:-4]
        else:
            nome_banco = base

    return sgbd[:50], ip_serv[:100], nome_banco[:255], caminho_banco[:255], conexao[:255]


# ==============================================================================
# PREPARAÇÃO DE ESTRUTURA NO POSTGRESQL (INCLUINDO WEBSERVICES DEDICADOS)
# ==============================================================================
def garantir_estrutura_banco(cursor):
    print("[1/7] Verificando estrutura de tabelas e ajustando tamanhos de colunas...")

    # Garante coluna porta em servidores_clientes_dedicados
    cursor.execute("""
        ALTER TABLE servidores_clientes_dedicados
        ADD COLUMN IF NOT EXISTS porta VARCHAR(20) DEFAULT '';
    """)

    # NOVA TABELA: WebServices dos Clientes Dedicados
    cursor.execute("""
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

    # Alarga automaticamente qualquer coluna VARCHAR curta (< 300) nas tabelas de negócio
    # para VARCHAR(500), evitando erros de 'value too long for type character varying(50)'
    # em bancos criados em versões anteriores do schema (sem alterar tipos DATE, INT ou BOOLEAN).
    cursor.execute("""
        DO $$
        DECLARE
            r RECORD;
        BEGIN
            FOR r IN
                SELECT table_name, column_name
                FROM information_schema.columns
                WHERE table_schema = 'public'
                  AND data_type = 'character varying'
                  AND table_name IN (
                      'clientes_dedicados',
                      'servidores_clientes_dedicados',
                      'bancos_dedicados',
                      'webservices_dedicados',
                      'clientes_compartilhados',
                      'bancos_nuvem_compartilhada',
                      'usuarios_nuvem_compartilhada',
                      'webservices_compartilhados',
                      'fortesrh',
                      'clientes_cancelados'
                  )
                  AND character_maximum_length IS NOT NULL
                  AND character_maximum_length < 300
            LOOP
                EXECUTE format(
                    'ALTER TABLE %I ALTER COLUMN %I TYPE VARCHAR(500)',
                    r.table_name,
                    r.column_name
                );
            END LOOP;
        END $$;
    """)


def limpar_dados_anteriores(cursor):
    """Limpa apenas as tabelas de negócio (preservando usuarios_sistema e logs_auditoria)."""
    print("[2/7] Limpando dados antigos para carga limpa e sem duplicidades...")
    cursor.execute("""
        TRUNCATE TABLE
            webservices_dedicados,
            servidores_clientes_dedicados,
            bancos_dedicados,
            clientes_dedicados,
            webservices_compartilhados,
            usuarios_nuvem_compartilhada,
            bancos_nuvem_compartilhada,
            clientes_compartilhados,
            fortesrh,
            clientes_cancelados
        RESTART IDENTITY CASCADE;
    """)


# ==============================================================================
# LOCALIZADOR DE PLANILHAS (PASTA OU MIGRAÇÃO.ZIP)
# ==============================================================================
def resolver_caminhos_planilhas(pasta_base=".") -> dict:
    arquivos = {
        "dedicados": ARQUIVO_DEDICADOS,
        "compartilhados": ARQUIVO_COMPARTILHADOS,
        "webservices": ARQUIVO_WEBSERVICES,
    }

    # Se algum arquivo não estiver solto, procura em subpastas ou dentro de Migração.zip
    faltando = [
        k for k, nome in arquivos.items()
        if not os.path.exists(os.path.join(pasta_base, nome))
    ]
    if faltando:
        zip_cand = os.path.join(pasta_base, "Migração.zip")
        if os.path.exists(zip_cand):
            pasta_ext = os.path.join(pasta_base, "_planilhas_migracao")
            os.makedirs(pasta_ext, exist_ok=True)
            print(f"Extraindo '{zip_cand}' para '{pasta_ext}'...")
            with zipfile.ZipFile(zip_cand, "r") as z:
                z.extractall(pasta_ext)
            pasta_base = pasta_ext

    resolvidos = {}
    for chave, nome in arquivos.items():
        caminho = os.path.join(pasta_base, nome)
        if not os.path.exists(caminho):
            raise FileNotFoundError(
                f"Planilha obrigatória não encontrada: '{nome}'.\n"
                f"Coloque as 3 planilhas (ou 'Migração.zip') na mesma pasta deste script."
            )
        resolvidos[chave] = caminho
    return resolvidos


# ==============================================================================
# AUXILIAR DE RESOLUÇÃO DE ID DE CLIENTE (POR CNPJ/CPF OU NOME NORMALIZADO)
# ==============================================================================
class IndiceClientes:
    def __init__(self):
        self.por_nome = {}
        self.por_doc = {}

    def registrar(self, id_cliente: int, nome: str, doc_digitos: str):
        kn = chave_nome(nome)
        if kn and kn not in self.por_nome:
            self.por_nome[kn] = id_cliente
        if doc_digitos and doc_digitos not in self.por_doc:
            self.por_doc[doc_digitos] = id_cliente

    def buscar(self, nome: str, doc_digitos: str = ""):
        if doc_digitos and doc_digitos in self.por_doc:
            return self.por_doc[doc_digitos]
        kn = chave_nome(nome)
        if kn and kn in self.por_nome:
            return self.por_nome[kn]
        # Fallback por prefixo para nomes truncados em 50 chars nas abas auxiliares
        if kn and len(kn) >= 18:
            for k_exist, cid in self.por_nome.items():
                if k_exist.startswith(kn) or kn.startswith(k_exist):
                    return cid
        return None


# ==============================================================================
# 1. MIGRAÇÃO: NUVEM DEDICADA + SERVIDORES + SGBD + RH DEDICADO
# ==============================================================================
def migrar_nuvem_dedicada(cursor, caminho_xlsx) -> tuple[IndiceClientes, dict]:
    print(f"[3/7] Processando planilha Dedicados: {os.path.basename(caminho_xlsx)}...")
    wb = openpyxl.load_workbook(caminho_xlsx, read_only=True, data_only=True)
    indice = IndiceClientes()
    resumo = {"clientes": 0, "servidores": 0, "bancos": 0, "rh_dedicado": 0}

    # --- ABA GERAL ---
    ws_geral = wb["GERAL"]
    for r_idx, row in enumerate(ws_geral.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        cliente_nome = limpar_texto(row[0] if len(row) > 0 else None, 255)
        if not cliente_nome or cliente_nome.upper() == "CLIENTE":
            continue

        doc_fmt, doc_dig = limpar_documento(row[1] if len(row) > 1 else None)
        qnt_servs = limpar_inteiro(row[2] if len(row) > 2 else None, 0)
        ad = limpar_texto(row[3] if len(row) > 3 else None, 100)
        ambiente = limpar_texto(row[4] if len(row) > 4 else None, 255)
        vpn = limpar_booleano(row[5] if len(row) > 5 else None)
        sgbd = limpar_texto(row[6] if len(row) > 6 else None, 50)

        cursor.execute(
            """
            INSERT INTO clientes_dedicados
                (cliente, cnpj_cpf, qnt_de_servs, ad, ambiente, vpn, sgbd, criado_por)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (cliente_nome, doc_fmt, qnt_servs, ad, ambiente, vpn, sgbd, "Migração Oficial"),
        )
        cid = cursor.fetchone()[0]
        indice.registrar(cid, cliente_nome, doc_dig)
        resumo["clientes"] += 1

    def obter_ou_criar_dedicado(nome_ref, doc_raw=None):
        doc_fmt, doc_dig = limpar_documento(doc_raw)
        cid = indice.buscar(nome_ref, doc_dig)
        if cid:
            return cid
        nome_limpo = limpar_texto(nome_ref, 255)
        if not nome_limpo:
            return None
        cursor.execute(
            """
            INSERT INTO clientes_dedicados
                (cliente, cnpj_cpf, qnt_de_servs, ad, ambiente, vpn, sgbd, criado_por)
            VALUES (%s, %s, 0, 'N/A', 'Dedicado', FALSE, '', 'Migração Oficial')
            RETURNING id
            """,
            (nome_limpo, doc_fmt),
        )
        novo_id = cursor.fetchone()[0]
        indice.registrar(novo_id, nome_limpo, doc_dig)
        resumo["clientes"] += 1
        return novo_id

    # --- ABA SERVIDORES ---
    ws_serv = wb["SERVIDORES"]
    lote_servidores = []
    for r_idx, row in enumerate(ws_serv.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        cliente_nome = limpar_texto(row[1] if len(row) > 1 else None, 255)
        if not cliente_nome or cliente_nome.upper() == "CLIENTE":
            continue

        cid = obter_ou_criar_dedicado(cliente_nome)
        if not cid:
            continue

        ip_pub, porta_pub = separar_ip_e_porta(row[2] if len(row) > 2 else None)
        ip_priv, porta_priv = separar_ip_e_porta(row[3] if len(row) > 3 else None)
        porta = porta_pub or porta_priv
        funcao = limpar_texto(row[4] if len(row) > 4 else None, 50)
        usuario = limpar_texto(row[5] if len(row) > 5 else None, 100)
        senha = limpar_texto(row[6] if len(row) > 6 else None, 150)
        hostname = limpar_texto(row[7] if len(row) > 7 else None, 150)

        lote_servidores.append((cid, funcao, ip_pub, ip_priv, porta, hostname, usuario, senha))

    if lote_servidores:
        execute_values(
            cursor,
            """
            INSERT INTO servidores_clientes_dedicados
                (cliente_id, tipo_servidor, ip_publico, ip_privado, porta, hostname, usuario, senha)
            VALUES %s
            """,
            lote_servidores,
        )
        resumo["servidores"] = len(lote_servidores)

    # Sincroniza qnt_de_servs real com base nos servidores importados
    cursor.execute("""
        UPDATE clientes_dedicados c
        SET qnt_de_servs = sub.total
        FROM (
            SELECT cliente_id, COUNT(*) AS total
            FROM servidores_clientes_dedicados
            GROUP BY cliente_id
        ) sub
        WHERE c.id = sub.cliente_id;
    """)

    # --- ABA SGBD ---
    ws_sgbd = wb["SGBD"]
    lote_bancos_ded = []
    for r_idx, row in enumerate(ws_sgbd.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        cliente_nome = limpar_texto(row[0] if len(row) > 0 else None, 255)
        if not cliente_nome or cliente_nome.upper() == "CLIENTE":
            continue

        doc_raw = row[6] if len(row) > 6 else None
        cid = obter_ou_criar_dedicado(cliente_nome, doc_raw)
        if not cid:
            continue

        sgbd = limpar_texto(row[1] if len(row) > 1 else None, 100)
        versao = limpar_texto(row[2] if len(row) > 2 else None, 100)
        user_bd = limpar_texto(row[3] if len(row) > 3 else None, 100)
        senha_bd = limpar_texto(row[4] if len(row) > 4 else None, 255)
        hqbird = limpar_sim_nao(row[5] if len(row) > 5 else None, padrao="Não")
        produtos = limpar_texto(row[7] if len(row) > 7 else None, 500)

        lote_bancos_ded.append((cid, sgbd, hqbird, versao, user_bd, senha_bd, produtos))

    if lote_bancos_ded:
        execute_values(
            cursor,
            """
            INSERT INTO bancos_dedicados
                (id_cliente, sgbd, hqbird, versao, usuario_banco, senha_banco, produtos)
            VALUES %s
            """,
            lote_bancos_ded,
        )
        resumo["bancos"] = len(lote_bancos_ded)

    # --- ABA RH (FortesRH Dedicado) ---
    ws_rh = wb["RH"]
    lote_rh_ded = []
    for r_idx, row in enumerate(ws_rh.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        cliente_nome = limpar_texto(row[0] if len(row) > 0 else None, 255)
        if not cliente_nome or cliente_nome.upper() == "CLIENTE":
            continue

        user_db = limpar_texto(row[1] if len(row) > 1 else None, 100)
        senha_db = limpar_texto(row[2] if len(row) > 2 else None, 100)
        url_acesso = limpar_texto(row[3] if len(row) > 3 else None, 500)
        lb = limpar_sim_nao(row[4] if len(row) > 4 else None, padrao="Não")
        ip_lb = restaurar_ip(row[5] if len(row) > 5 else None)[:50]
        versao_raw = limpar_texto(row[6] if len(row) > 6 else None, 50)
        if versao_raw.lower() == "atuaizado":
            versao_raw = "Atualizado"

        status = "Desativado" if "DESATIVAD" in cliente_nome.upper() else "Ativo"

        # Se encontrarmos o CNPJ no índice de dedicados, já enriquecemos o registro
        cnpj_vinc = ""
        cid_match = indice.buscar(cliente_nome)
        if cid_match:
            cursor.execute("SELECT cnpj_cpf FROM clientes_dedicados WHERE id = %s", (cid_match,))
            r_doc = cursor.fetchone()
            if r_doc and r_doc[0]:
                cnpj_vinc = r_doc[0][:50]

        lote_rh_ded.append((
            "Dedicado", cliente_nome, cnpj_vinc, url_acesso,
            "", "", "", user_db, senha_db, lb, ip_lb,
            status, "", versao_raw, "Migração Oficial"
        ))

    if lote_rh_ded:
        execute_values(
            cursor,
            """
            INSERT INTO fortesrh (
                tipo_ambiente, cliente, cnpj_cpf, url_acesso,
                servidor_app, banco_dados, pasta_web, usuario_db, senha_db,
                load_balance, ip_load_balance, status, web_aplication, versao, criado_por
            ) VALUES %s
            """,
            lote_rh_ded,
        )
        resumo["rh_dedicado"] = len(lote_rh_ded)

    wb.close()
    return indice, resumo


# ==============================================================================
# 2. MIGRAÇÃO: NUVEM COMPARTILHADA + BANCOS + USUÁRIOS + DESATIVADOS + RH COMP
# ==============================================================================
def extrair_linha_cancelado_inteligente(row):
    """
    Corrige automaticamente as linhas deslocadas da aba 'CLIENTES DESATIVADOS'
    onde o CPF/CNPJ caiu na coluna 7 em vez da coluna 5.
    """
    vals = list(row) + [None] * max(0, 24 - len(row))

    mercado = limpar_texto(vals[0], 100)
    tipo_nuvem = limpar_texto(vals[1], 50, padrao="Compartilhada")
    pod = limpar_inteiro(vals[2], 0)
    dt_criacao = limpar_data(vals[3], padrao=date.today())
    razao = limpar_texto(vals[4], 255)

    # Ignora cabeçalho duplicado (ex: linha 2 com 'INICIO DO CANCELAMENTO' na col 17)
    if not razao or razao.upper() in ("RAZÃO_SOCIAL", "RAZÃO SOCIAL"):
        return None
    if limpar_texto(vals[17]).upper().startswith("INICIO DO CANCELAMENTO"):
        # Na linha 2 da planilha, o cliente é real mas as cols 17..22 repetem cabeçalho
        vals[17:23] = [None] * 6

    col5_fmt, col5_dig = limpar_documento(vals[5])
    col7_fmt, col7_dig = limpar_documento(vals[7])

    # Detecta deslocamento: coluna 5 vazia e coluna 7 com CPF/CNPJ válido (11 ou 14 dígitos)
    deslocado = (not col5_dig) and (len(col7_dig) in (11, 14) or "/" in str(vals[7] or "") or "-" in str(vals[7] or ""))

    if not deslocado:
        cnpj_fmt = col5_fmt
        razao_antiga = limpar_texto(vals[6], 255)
        cod_ag = limpar_texto(vals[7], 100)
        pasta_rede = limpar_texto(vals[8], 255)
        contato = limpar_texto(vals[9], 150)
        qnt_usu = limpar_inteiro(vals[10], 0)
        origem = limpar_texto(vals[11], 100)
        telefone = limpar_texto(vals[12], 100)
        email = limpar_texto(vals[13], 150)
        sistemas = limpar_texto(vals[14], 255)
        status_cli = limpar_texto(vals[15], 100, padrao="Desativado")
        tipo_banco = limpar_texto(vals[16], 100)
    else:
        cnpj_fmt = col7_fmt
        razao_antiga = limpar_texto(vals[6], 255)
        cod_ag = limpar_texto(vals[8], 100)
        pasta_rede = limpar_texto(vals[9], 255)
        contato = limpar_texto(vals[10], 150)
        qnt_usu = limpar_inteiro(vals[11], 0)
        origem = limpar_texto(vals[12], 100)
        telefone = limpar_texto(vals[13], 100)
        email = limpar_texto(vals[14], 150)

        # Nas linhas deslocadas, vals[16] pode conter 'SQL'/'FB' ou o nome do sistema ('Total Contador...')
        v15 = limpar_texto(vals[15], 255)
        v16 = limpar_texto(vals[16], 255)
        if v16.upper() in ("FB", "SQL", "FIREBIRD", "MSSQL"):
            sistemas = v15
            tipo_banco = v16[:100]
        else:
            sistemas = v16 or v15
            v18_txt = limpar_texto(vals[18], 50)
            tipo_banco = v18_txt if v18_txt.upper() in ("FB", "SQL", "FIREBIRD", "MSSQL") else ""
        status_cli = "Desativado"

    dt_ini = limpar_data(vals[17], padrao=None)
    dt_fim = limpar_data(vals[18], padrao=None)
    chamado = limpar_texto(vals[19], 100)

    # Limpa eventual IP numérico dentro de caminho_banco
    cam_bruto = limpar_texto(vals[20], 255)
    if ":" in cam_bruto:
        p1, p2 = cam_bruto.split(":", 1)
        cam_banco = f"{restaurar_ip(p1)}:{p2}"[:255]
    else:
        cam_banco = restaurar_ip(cam_bruto)[:255]

    tecnico = limpar_texto(vals[21], 255)
    status_canc = limpar_texto(vals[22], 100, padrao="Desativado")

    return (
        mercado, tipo_nuvem, pod, dt_criacao, razao, cnpj_fmt,
        razao_antiga, cod_ag, pasta_rede, contato, qnt_usu,
        origem, telefone, email, sistemas, status_cli, tipo_banco,
        dt_ini, dt_fim, chamado, cam_banco, tecnico, status_canc,
        "Migração Oficial"
    )


def migrar_nuvem_compartilhada(cursor, caminho_xlsx) -> tuple[IndiceClientes, dict]:
    print(f"[4/7] Processando planilha Compartilhados: {os.path.basename(caminho_xlsx)}...")
    wb = openpyxl.load_workbook(caminho_xlsx, read_only=True, data_only=True)
    indice = IndiceClientes()
    resumo = {
        "clientes": 0,
        "clientes_auto_criados": 0,
        "bancos": 0,
        "usuarios": 0,
        "cancelados": 0,
        "rh_compartilhado": 0,
    }

    # --- 1. ABA CLIENTES ---
    ws_cli = wb["CLIENTES"]
    for r_idx, row in enumerate(ws_cli.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        razao = limpar_texto(row[4] if len(row) > 4 else None, 255)
        if not razao or razao.upper() in ("RAZÃO SOCIAL", "RAZAO SOCIAL"):
            continue

        mercado = limpar_texto(row[0] if len(row) > 0 else None, 150)
        tipo_nuvem = limpar_texto(row[1] if len(row) > 1 else None, 255, padrao="Compartilhada")
        pod = limpar_inteiro(row[2] if len(row) > 2 else None, 0)
        dt_criacao = limpar_data(row[3] if len(row) > 3 else None, padrao=date.today())
        doc_fmt, doc_dig = limpar_documento(row[5] if len(row) > 5 else None)
        antigos = limpar_texto(row[6] if len(row) > 6 else None, 255)
        cod_ag = limpar_texto(row[7] if len(row) > 7 else None, 255)
        pasta = limpar_texto(row[8] if len(row) > 8 else None, 150)
        contato = limpar_texto(row[9] if len(row) > 9 else None, 100)
        qnt_usu = limpar_inteiro(row[10] if len(row) > 10 else None, 0)
        origem = limpar_texto(row[11] if len(row) > 11 else None, 100)
        telefone = limpar_texto(row[12] if len(row) > 12 else None, 255)
        email = limpar_texto(row[13] if len(row) > 13 else None, 150)
        sistemas = limpar_texto(row[14] if len(row) > 14 else None, 255)
        status = limpar_texto(row[15] if len(row) > 15 else None, 255, padrao="Ativo")
        banco_tipo = limpar_texto(row[16] if len(row) > 16 else None, 255)

        cursor.execute(
            """
            INSERT INTO clientes_compartilhados (
                mercado, tipo_nuvem, pod, data_criacao, razao_social, cpf_cnpj,
                razao_social_antigos, cod_ag, pasta_rede, contato, qnt_usuarios,
                origem, telefone, email, sistemas, status, tipo_de_banco,
                valor_seguro, criado_por
            ) VALUES (
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s,
                'N/A', 'Migração Oficial'
            ) RETURNING id
            """,
            (
                mercado, tipo_nuvem, pod, dt_criacao, razao, doc_fmt,
                antigos, cod_ag, pasta, contato, qnt_usu,
                origem, telefone, email, sistemas, status, banco_tipo,
            ),
        )
        cid = cursor.fetchone()[0]
        indice.registrar(cid, razao, doc_dig)
        resumo["clientes"] += 1

    def obter_ou_criar_compartilhado(razao_ref, mercado_ref="", doc_raw=None, sgbd_ref=""):
        doc_fmt, doc_dig = limpar_documento(doc_raw)
        cid = indice.buscar(razao_ref, doc_dig)
        if cid:
            return cid
        razao_limpa = limpar_texto(razao_ref, 255)
        if not razao_limpa:
            return None
        cursor.execute(
            """
            INSERT INTO clientes_compartilhados (
                mercado, tipo_nuvem, pod, razao_social, cpf_cnpj,
                qnt_usuarios, status, tipo_de_banco, valor_seguro, criado_por
            ) VALUES (%s, 'Compartilhada', 0, %s, %s, 0, 'Verificar Base', %s, 'N/A', 'Migração Oficial')
            RETURNING id
            """,
            (limpar_texto(mercado_ref, 150), razao_limpa, doc_fmt, limpar_texto(sgbd_ref, 255)),
        )
        novo_id = cursor.fetchone()[0]
        indice.registrar(novo_id, razao_limpa, doc_dig)
        resumo["clientes_auto_criados"] += 1
        return novo_id

    # --- 2. ABA BANCOS DE DADOS ---
    print("      -> Vinculando 10.500+ bancos de dados compartilhados...")
    ws_bd = wb["BANCOS DE DADOS"]
    lote_bancos = []
    for r_idx, row in enumerate(ws_bd.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        razao = limpar_texto(row[1] if len(row) > 1 else None, 255)
        if not razao or razao.upper() in ("RAZÃO SOCIAL", "RAZAO SOCIAL"):
            continue

        segmento = limpar_texto(row[0] if len(row) > 0 else None, 50)
        sgbd, ip_serv, nome_bd, cam_bd, cam_con = interpretar_conexao_compartilhada(
            row[2] if len(row) > 2 else None,
            row[3] if len(row) > 3 else None,
            row[4] if len(row) > 4 else None,
        )
        cid = obter_ou_criar_compartilhado(razao, mercado_ref=segmento, sgbd_ref=sgbd)
        if not cid:
            continue

        lote_bancos.append((
            cid, sgbd, segmento, ip_serv, nome_bd, cam_bd, cam_con, "", "", "", razao
        ))

    if lote_bancos:
        execute_values(
            cursor,
            """
            INSERT INTO bancos_nuvem_compartilhada (
                id_cliente, sgbd, segmento, ip_servidor, nome_banco,
                caminho_banco, caminho_conexao, versao, usuario_banco, senha_banco, razao_social
            ) VALUES %s
            """,
            lote_bancos,
            page_size=1000,
        )
        resumo["bancos"] = len(lote_bancos)

    # --- 3. ABA USUARIOS ---
    print("      -> Vinculando 10.800+ usuários da nuvem compartilhada...")
    ws_usu = wb["USUARIOS"]
    lote_usuarios = []
    for r_idx, row in enumerate(ws_usu.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        razao = limpar_texto(row[1] if len(row) > 1 else None, 255)
        email_u = limpar_texto(row[2] if len(row) > 2 else None, 255)
        if not razao or not email_u or "E-MAIL" in email_u.upper():
            continue

        mercado_u = limpar_texto(row[0] if len(row) > 0 else None, 150)
        cid = obter_ou_criar_compartilhado(razao, mercado_ref=mercado_u)
        if not cid:
            continue

        nome_curto = email_u.split("@")[0][:255]
        lote_usuarios.append((cid, nome_curto, email_u, "Usuário"))

    if lote_usuarios:
        execute_values(
            cursor,
            """
            INSERT INTO usuarios_nuvem_compartilhada
                (id_cliente, nome_usuario, email_usuario, perfil)
            VALUES %s
            """,
            lote_usuarios,
            page_size=1000,
        )
        resumo["usuarios"] = len(lote_usuarios)

    # --- 4. ABA CLIENTES DESATIVADOS ---
    print("      -> Importando histórico de Clientes Cancelados / Desativados...")
    ws_canc = wb["CLIENTES DESATIVADOS"]
    lote_cancelados = []
    for r_idx, row in enumerate(ws_canc.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        tupla_canc = extrair_linha_cancelado_inteligente(row)
        if tupla_canc:
            lote_cancelados.append(tupla_canc)

    if lote_cancelados:
        execute_values(
            cursor,
            """
            INSERT INTO clientes_cancelados (
                mercado, tipo_nuvem, pod, data_criacao, cliente_razao, cnpj_cpf,
                razao_social_antiga, cod_ag, pasta_rede, contato, qnt_usuarios,
                origem, telefone, email, sistemas, status, tipo_banco,
                inicio_cancelamento, final_cancelamento, chamado, caminho_banco,
                tecnico_responsavel, status_cancelamento, criado_por
            ) VALUES %s
            """,
            lote_cancelados,
            page_size=1000,
        )
        resumo["cancelados"] = len(lote_cancelados)

    # --- 5. ABA FORTESRH_COMPARTILHADO ---
    ws_rh_comp = wb["FORTESRH_COMPARTILHADO"]
    lote_rh_comp = []
    for r_idx, row in enumerate(ws_rh_comp.iter_rows(values_only=True), 1):
        if r_idx == 1 or not row:
            continue
        razao = limpar_texto(row[2] if len(row) > 2 else None, 255)
        if not razao or razao.upper() in ("RAZÃO SOCIAL", "RAZAO SOCIAL"):
            continue

        status = limpar_texto(row[0] if len(row) > 0 else None, 50, padrao="Ativo")
        dt_inc = limpar_data(row[1] if len(row) > 1 else None, padrao=date.today())
        doc_fmt, _ = limpar_documento(row[3] if len(row) > 3 else None)
        serv_app = restaurar_ip(row[4] if len(row) > 4 else None)[:150]
        banco_rh = limpar_texto(row[5] if len(row) > 5 else None, 150)
        pasta_web = limpar_texto(row[6] if len(row) > 6 else None, 150)
        web_app = limpar_texto(row[7] if len(row) > 7 else None, 255)
        url = limpar_texto(row[8] if len(row) > 8 else None, 500)

        lote_rh_comp.append((
            "Compartilhado", razao, doc_fmt, url, serv_app, banco_rh,
            pasta_web, "", "", "Não", "", status, dt_inc, web_app, "", "Migração Oficial"
        ))

    if lote_rh_comp:
        execute_values(
            cursor,
            """
            INSERT INTO fortesrh (
                tipo_ambiente, cliente, cnpj_cpf, url_acesso, servidor_app, banco_dados,
                pasta_web, usuario_db, senha_db, load_balance, ip_load_balance,
                status, data_criacao, web_aplication, versao, criado_por
            ) VALUES %s
            """,
            lote_rh_comp,
        )
        resumo["rh_compartilhado"] = len(lote_rh_comp)

    wb.close()
    return indice, resumo


# ==============================================================================
# 3. MIGRAÇÃO: MAPA DE INTEGRAÇÃO WEBSERVICE (DEDICADOS + 4 ABAS COMPARTILHADOS)
# ==============================================================================
def migrar_webservices(
    cursor,
    caminho_xlsx,
    indice_dedicados: IndiceClientes,
    indice_compartilhados: IndiceClientes,
) -> dict:
    print(f"[5/7] Processando Mapa de WebServices: {os.path.basename(caminho_xlsx)}...")
    wb = openpyxl.load_workbook(caminho_xlsx, read_only=True, data_only=True)
    resumo = {"ws_dedicados": 0, "ws_compartilhados": 0}

    for nome_aba in wb.sheetnames:
        ws = wb[nome_aba]
        eh_aba_dedicados = "DEDICADO" in nome_aba.upper()

        lote_ded = []
        lote_comp = []

        for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if r_idx == 1 or not row:
                continue

            mercado = limpar_texto(row[0] if len(row) > 0 else None, 100)
            cliente_nome = limpar_texto(row[1] if len(row) > 1 else None, 255)
            if not cliente_nome or cliente_nome.upper() == "CLIENTE":
                continue

            doc_fmt, doc_dig = limpar_documento(row[2] if len(row) > 2 else None)
            integracao = limpar_texto(row[3] if len(row) > 3 else None, 150)
            servidor_ws = restaurar_ip(row[4] if len(row) > 4 else None)[:100]
            porta = limpar_texto(row[5] if len(row) > 5 else None, 20)
            soap = limpar_texto(row[6] if len(row) > 6 else None, 500)
            wsdl = limpar_texto(row[7] if len(row) > 7 else None, 500)
            if wsdl.strip("-") == "":
                wsdl = ""
            str_con = limpar_texto(row[8] if len(row) > 8 else None, 500)
            user_bd = limpar_texto(row[9] if len(row) > 9 else None, 100)
            pass_bd = limpar_texto(row[10] if len(row) > 10 else None, 100)

            if eh_aba_dedicados:
                cid = indice_dedicados.buscar(cliente_nome, doc_dig)
                if not cid:
                    # Cria o cliente dedicado caso conste apenas no mapa de WebService
                    cursor.execute(
                        """
                        INSERT INTO clientes_dedicados
                            (cliente, cnpj_cpf, qnt_de_servs, ad, ambiente, vpn, sgbd, criado_por)
                        VALUES (%s, %s, 0, 'N/A', 'Dedicado', FALSE, '', 'Migração Oficial')
                        RETURNING id
                        """,
                        (cliente_nome, doc_fmt),
                    )
                    cid = cursor.fetchone()[0]
                    indice_dedicados.registrar(cid, cliente_nome, doc_dig)

                lote_ded.append((
                    cid, mercado, integracao, servidor_ws, porta,
                    soap, wsdl, str_con, user_bd, pass_bd
                ))
            else:
                cid = indice_compartilhados.buscar(cliente_nome, doc_dig)
                if not cid:
                    cursor.execute(
                        """
                        INSERT INTO clientes_compartilhados (
                            mercado, tipo_nuvem, pod, razao_social, cpf_cnpj,
                            qnt_usuarios, status, tipo_de_banco, valor_seguro, criado_por
                        ) VALUES (%s, 'Compartilhada', 0, %s, %s, 0, 'Ativo', '', 'N/A', 'Migração Oficial')
                        RETURNING id
                        """,
                        (mercado, cliente_nome, doc_fmt),
                    )
                    cid = cursor.fetchone()[0]
                    indice_compartilhados.registrar(cid, cliente_nome, doc_dig)

                lote_comp.append((
                    cid, integracao, servidor_ws, porta,
                    soap, wsdl, str_con, user_bd, pass_bd
                ))

        if lote_ded:
            execute_values(
                cursor,
                """
                INSERT INTO webservices_dedicados (
                    id_cliente, mercado, integracao, servidor_ws, porta,
                    endereco_soap, endereco_wsdl, string_conexao_bd, usuario_bd, senha_bd
                ) VALUES %s
                """,
                lote_ded,
            )
            resumo["ws_dedicados"] += len(lote_ded)

        if lote_comp:
            execute_values(
                cursor,
                """
                INSERT INTO webservices_compartilhados (
                    id_cliente, integracao, servidor_ws, porta,
                    endereco_soap, endereco_wsdl, string_conexao_bd, usuario_bd, senha_bd
                ) VALUES %s
                """,
                lote_comp,
            )
            resumo["ws_compartilhados"] += len(lote_comp)

    wb.close()
    return resumo


# ==============================================================================
# EXECUÇÃO PRINCIPAL DA MIGRAÇÃO
# ==============================================================================
def executar_migracao():
    print("=" * 72)
    print("       PROTON ERP — MIGRAÇÃO OFICIAL DAS PLANILHAS PARA POSTGRESQL")
    print("=" * 72)

    caminhos = resolver_caminhos_planilhas(".")
    conexao = DatabaseConnection.get_connection()
    if not conexao:
        print("\n[ERRO] Não foi possível conectar ao PostgreSQL!")
        print("Verifique o arquivo 'config_banco.properties' antes de rodar este script.")
        sys.exit(1)

    inicio = datetime.now()
    try:
        conexao.autocommit = False
        cursor = conexao.cursor()

        garantir_estrutura_banco(cursor)
        limpar_dados_anteriores(cursor)

        ind_ded, res_ded = migrar_nuvem_dedicada(cursor, caminhos["dedicados"])
        ind_comp, res_comp = migrar_nuvem_compartilhada(cursor, caminhos["compartilhados"])
        res_ws = migrar_webservices(cursor, caminhos["webservices"], ind_ded, ind_comp)

        print("[6/7] Sincronizando contagem de usuários e gravando log de auditoria...")
        cursor.execute("""
            UPDATE clientes_compartilhados c
            SET qnt_usuarios = GREATEST(COALESCE(c.qnt_usuarios, 0), sub.total)
            FROM (
                SELECT id_cliente, COUNT(*) AS total
                FROM usuarios_nuvem_compartilhada
                GROUP BY id_cliente
            ) sub
            WHERE c.id = sub.id_cliente;
        """)

        detalhe_log = (
            f"Carga oficial concluída: Dedicados={res_ded['clientes']} "
            f"(Servs={res_ded['servidores']}, SGBD={res_ded['bancos']}, WS={res_ws['ws_dedicados']}) | "
            f"Compartilhados={res_comp['clientes'] + res_comp['clientes_auto_criados']} "
            f"(Bancos={res_comp['bancos']}, Users={res_comp['usuarios']}, WS={res_ws['ws_compartilhados']}) | "
            f"FortesRH={res_ded['rh_dedicado'] + res_comp['rh_compartilhado']} | "
            f"Cancelados={res_comp['cancelados']}"
        )
        cursor.execute(
            "INSERT INTO logs_auditoria (usuario_email, acao, detalhes) VALUES (%s, %s, %s)",
            ("Migração Oficial", "MIGRACAO_PLANILHAS", detalhe_log),
        )

        print("[7/7] Efetuando COMMIT da transação no PostgreSQL...")
        conexao.commit()
        cursor.close()

        duracao = (datetime.now() - inicio).total_seconds()
        print("\n" + "=" * 72)
        print(f"  MIGRAÇÃO CONCLUÍDA COM SUCESSO EM {duracao:.1f} SEGUNDOS!")
        print("=" * 72)
        print(f"  • Clientes Dedicados..............: {res_ded['clientes']}")
        print(f"  • Servidores Dedicados............: {res_ded['servidores']}")
        print(f"  • Bancos SGBD Dedicados...........: {res_ded['bancos']}")
        print(f"  • WebServices Dedicados (NOVO)....: {res_ws['ws_dedicados']}")
        print("-" * 72)
        print(f"  • Clientes Compartilhados (Aba)...: {res_comp['clientes']}")
        print(f"  • Clientes Vinculados Auxiliares..: {res_comp['clientes_auto_criados']}")
        print(f"  • Bancos Nuvem Compartilhada......: {res_comp['bancos']}")
        print(f"  • Usuários Nuvem Compartilhada....: {res_comp['usuarios']}")
        print(f"  • WebServices Compartilhados......: {res_ws['ws_compartilhados']}")
        print("-" * 72)
        print(f"  • FortesRH (Dedicado + Comp.).....: {res_ded['rh_dedicado'] + res_comp['rh_compartilhado']}")
        print(f"  • Clientes Cancelados/Desativados.: {res_comp['cancelados']}")
        print("=" * 72)

    except Exception as e:
        conexao.rollback()
        print(f"\n[ERRO CRÍTICO — ROLLBACK EXECUTADO] Nenhum dado parcial foi salvo.\nDetalhe: {e}")
        raise
    finally:
        conexao.close()


if __name__ == "__main__":
    executar_migracao()