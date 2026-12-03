import os
import json
import subprocess
from datetime import datetime
from util.caminhos import caminho_gravavel
from util.database import DatabaseConnection


class GerenciadorAtualizacao:
    """
    Controla a versão atual do Proton ERP, compara com o servidor (via banco PostgreSQL
    em controle_versao ou via versao.json na pasta compartilhada da rede) e dispara
    o atualizador rápido sob demanda.
    """

    VERSAO_SISTEMA = "1.1.0"
    PASTA_REDE_RAIZ = r"\\132.226.255.120\Proton_ERP"
    PASTA_REDE_ATUAL = r"\\132.226.255.120\Proton_ERP\Atual"
    INSTALADOR_REDE = r"\\132.226.255.120\Proton_ERP\Instalador_Proton.exe"

    @staticmethod
    def _normalizar_tupla_versao(versao_str: str) -> tuple:
        if not versao_str:
            return (0, 0, 0)
        limpa = str(versao_str).strip().lower().lstrip("v")
        partes = []
        for p in limpa.split("."):
            digs = "".join(c for c in p if c.isdigit())
            partes.append(int(digs) if digs else 0)
        while len(partes) < 3:
            partes.append(0)
        return tuple(partes[:3])

    @classmethod
    def versao_local_instalada(cls) -> str:
        arq_local = caminho_gravavel("versao.json")
        if os.path.exists(arq_local):
            try:
                with open(arq_local, "r", encoding="utf-8") as f:
                    dados = json.load(f)
                v = str(dados.get("versao", "")).strip()
                if v:
                    return v
            except Exception:
                pass
        return cls.VERSAO_SISTEMA

    @classmethod
    def verificar_atualizacao_disponivel(cls) -> dict:
        """
        Verifica se há nova versão priorizando o arquivo real publicado na pasta Atual da rede.
        Isso impede falsos loops caso a tabela controle_versao tenha um número maior do que
        o pacote realmente disponível em \\132.226.255.120\Proton_ERP\Atual.
        """
        v_local = cls.versao_local_instalada()
        tupla_local = cls._normalizar_tupla_versao(v_local)

        v_remota = v_local
        notas = "Melhorias de desempenho, estabilidade e segurança."
        data_build = ""
        leu_da_rede = False

        # 1. Fonte Primária Oficial: versao.json na pasta Atual\ da rede
        arq_rede = os.path.join(cls.PASTA_REDE_ATUAL, "versao.json")
        try:
            if os.path.exists(arq_rede):
                with open(arq_rede, "r", encoding="utf-8") as f:
                    dados = json.load(f)
                vr = str(dados.get("versao", "")).strip()
                if vr:
                    leu_da_rede = True
                    v_remota = vr
                    notas = dados.get("notas", notas)
                    data_build = dados.get("data_publicacao", "")
            else:
                # Fallback por data do Proton.exe caso versao.json não tenha sido copiado para Atual\
                exe_rede = os.path.join(cls.PASTA_REDE_ATUAL, "Proton.exe")
                exe_local = caminho_gravavel("Proton.exe")
                if os.path.exists(exe_rede) and os.path.exists(exe_local):
                    leu_da_rede = True
                    mtime_rede = os.path.getmtime(exe_rede)
                    mtime_local = os.path.getmtime(exe_local)
                    if (mtime_rede - mtime_local) > 60:
                        dt_str = datetime.fromtimestamp(mtime_rede).strftime("%d/%m/%Y %H:%M")
                        return {
                            "disponivel": True,
                            "versao_local": v_local,
                            "versao_remota": f"{v_local} (Build {dt_str})",
                            "notas": "Nova compilação publicada na pasta oficial do servidor.",
                            "data_build": dt_str,
                        }
        except Exception:
            pass

        # 2. Só consulta o PostgreSQL se a pasta da rede NÃO estiver acessível no momento
        if not leu_da_rede:
            try:
                conn = DatabaseConnection.get_connection()
                if conn:
                    cur = conn.cursor()
                    cur.execute(
                        "SELECT versao_db, COALESCE(descricao, ''), TO_CHAR(data_atualizacao, 'DD/MM/YYYY HH24:MI') "
                        "FROM controle_versao ORDER BY id DESC LIMIT 1"
                    )
                    row = cur.fetchone()
                    cur.close()
                    conn.close()
                    if row and row[0]:
                        vr_db = str(row[0]).strip()
                        if cls._normalizar_tupla_versao(vr_db) > tupla_local:
                            v_remota = vr_db
                            if row[1]:
                                notas = row[1]
                            data_build = row[2] or data_build
            except Exception:
                pass

        tem_update = cls._normalizar_tupla_versao(v_remota) > tupla_local
        return {
            "disponivel": tem_update,
            "versao_local": v_local,
            "versao_remota": v_remota,
            "notas": notas,
            "data_build": data_build,
        }

    @classmethod
    def disparar_atualizador_externo(cls) -> tuple[bool, str]:
        """
        Procura o Instalador_Proton.exe (primeiro localmente em C:\Proton_ERP, depois na rede)
        e o inicia em processo separado para atualizar o sistema.
        """
        candidatos = [
            caminho_gravavel("Instalador_Proton.exe"),
            r"C:\Proton_ERP\Instalador_Proton.exe",
            cls.INSTALADOR_REDE,
        ]
        for exe in candidatos:
            try:
                if os.path.exists(exe):
                    subprocess.Popen([exe], cwd=os.path.dirname(exe))
                    return True, exe
            except Exception:
                continue
        return False, "Não foi possível localizar o 'Instalador_Proton.exe' local ou na rede (verifique sua VPN)."
