import os
import base64
import configparser
import psycopg2
from datetime import datetime
from util.logger import LoggerAuditoria
from util.caminhos import caminho_gravavel


class DatabaseConnection:
    ARQUIVO_CONFIG = caminho_gravavel('config_banco.properties')

    @staticmethod
    def _codificar_senha(senha_pura: str) -> str:
        if not senha_pura:
            return ''
        b64 = base64.b64encode(senha_pura.encode('utf-8')).decode('utf-8')
        return f'ENC:{b64}'

    @staticmethod
    def _decodificar_senha(valor_salvo: str) -> str:
        if not valor_salvo:
            return ''
        valor_salvo = valor_salvo.strip()
        if valor_salvo.startswith('ENC:'):
            try:
                b64 = valor_salvo[4:]
                return base64.b64decode(b64.encode('utf-8')).decode('utf-8')
            except Exception:
                return ''
        return valor_salvo

    @classmethod
    def carregar_parametros(cls) -> dict:
        padrao = {
            'ip_servidor': 'localhost',
            'porta_db': '5432',
            'nome_banco': 'proton',
            'usuario_db': 'postgres',
            'senha_db': ''
        }

        if not os.path.exists(cls.ARQUIVO_CONFIG):
            return padrao

        try:
            config = configparser.ConfigParser(interpolation=None)
            with open(cls.ARQUIVO_CONFIG, 'r', encoding='utf-8', errors='replace') as f:
                conteudo = '[DEFAULT]\n' + f.read()
            config.read_string(conteudo)

            secao = config['DEFAULT']
            return {
                'ip_servidor': secao.get('ip_servidor', 'localhost').strip(),
                'porta_db': secao.get('porta_db', '5432').strip() or '5432',
                'nome_banco': secao.get('nome_banco', 'proton').strip(),
                'usuario_db': secao.get('usuario_db', 'postgres').strip(),
                'senha_db': cls._decodificar_senha(secao.get('senha_db', ''))
            }
        except Exception as e:
            LoggerAuditoria.erro(f'Erro ao ler {cls.ARQUIVO_CONFIG}: {e}')
            return padrao

    @classmethod
    def salvar_parametros(cls, ip_servidor, porta_db, nome_banco, usuario_db, senha_pura):
        senha_codificada = cls._codificar_senha(senha_pura)
        agora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')

        linhas = [
            '# Configurações de Conexão Proton ERP',
            f'# Atualizado em: {agora}',
            f'ip_servidor={ip_servidor.strip()}',
            f'porta_db={str(porta_db).strip() or "5432"}',
            f'nome_banco={nome_banco.strip()}',
            f'usuario_db={usuario_db.strip()}',
            f'senha_db={senha_codificada}',
            ''
        ]

        with open(cls.ARQUIVO_CONFIG, 'w', encoding='utf-8') as f:
            f.write('\n'.join(linhas))

    @staticmethod
    def testar_conexao(ip_servidor, porta_db, nome_banco, usuario_db, senha_pura):
        """Testa os parâmetros informados na tela e devolve (sucesso: bool, mensagem: str)."""
        try:
            conn = psycopg2.connect(
                host=ip_servidor.strip(),
                port=int(str(porta_db).strip() or 5432),
                database=nome_banco.strip(),
                user=usuario_db.strip(),
                password=senha_pura,
                connect_timeout=5
            )
            conn.close()
            return True, 'Conexão estabelecida com sucesso no servidor PostgreSQL!'
        except Exception as e:
            return False, f'Não foi possível conectar ao banco de dados:\n{e}'

    @classmethod
    def get_connection(cls):
        params = cls.carregar_parametros()
        #Teste de acesso senha_db_real = 'tec@123'
        try:
            conexao = psycopg2.connect(
                host=params['ip_servidor'],
                port=int(params['porta_db'] or 5432),
                database=params['nome_banco'],
                user=params['usuario_db'],
                password=params['senha_db'],
                connect_timeout=5
            )
            return conexao
        except Exception as e:
            LoggerAuditoria.erro(
                f"Erro ao conectar à Base de Dados ({params['ip_servidor']}:{params['porta_db']}): {e}"
            )
            return None