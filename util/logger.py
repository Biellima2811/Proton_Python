from datetime import datetime
from util.caminhos import caminho_gravavel

class LoggerAuditoria:
    @staticmethod
    def registrar(usuario, acao, detalhes):
        """
        Grava a ação no ficheiro local (auditoria_proton.log) e também
        na tabela 'logs_auditoria' do PostgreSQL para consulta centralizada.
        """
        agora = datetime.now()
        data_hora_str = agora.strftime("%d/%m/%Y - %H:%M:%S")
        usuario_str = str(usuario).strip() if usuario else "Sistema"
        acao_str = str(acao).strip()
        detalhes_str = str(detalhes).strip()

        # 1. Gravação no ficheiro local (backup de segurança)
        mensagem = f"[{data_hora_str}] Usuario: {usuario_str} | ACAO: {acao_str} | DETALHES: {detalhes_str}\n"
        try:
            with open(caminho_gravavel("auditoria_proton.log"), "a", encoding="utf-8") as f:
                f.write(mensagem)
        except Exception as e:
            print(f"Erro ao gravar log local: {e}")

        # 2. Gravação centralizada no PostgreSQL (tabela logs_auditoria)
        try:
            from util.database import DatabaseConnection
            conexao = DatabaseConnection.get_connection()
            if conexao:
                try:
                    cursor = conexao.cursor()
                    sql = """
                        INSERT INTO logs_auditoria (usuario_email, acao, detalhes)
                        VALUES (%s, %s, %s)
                    """
                    cursor.execute(sql, (usuario_str, acao_str, detalhes_str))
                    conexao.commit()
                    cursor.close()
                finally:
                    conexao.close()
        except Exception:
            # Se o banco estiver indisponível no momento, o registo local já está garantido
            pass

    @staticmethod
    def erro(detalhes):
        """
        Grava erros técnicos do sistema (exceções, falhas de conexão) apenas no ficheiro local
        para não gerar recursão caso o banco de dados esteja offline.
        """
        agora = datetime.now()
        data_hora_str = agora.strftime("%d/%m/%Y - %H:%M:%S")
        mensagem = f"[{data_hora_str}] SISTEMA | ERRO | DETALHES: {detalhes}\n"

        try:
            with open(caminho_gravavel("auditoria_proton.log"), "a", encoding="utf-8") as f:
                f.write(mensagem)
        except Exception:
            pass