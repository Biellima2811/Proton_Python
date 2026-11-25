from util.database import DatabaseConnection

def higienizar_banco():
    print("A iniciar higienização da base de dados...")
    conexao = DatabaseConnection.get_connection()
    if not conexao:
        print("Erro: Sem conexão com o banco de dados.")
        return
        
    cursor = conexao.cursor()
    
    try:
        # 1. Limpar strings "None" e converter NULLs para strings vazias em todos os campos
        colunas = ['tipo_servidor', 'hostname', 'ip_publico', 'ip_privado', 'porta', 'usuario', 'senha']
        for col in colunas:
            cursor.execute(f"UPDATE servidores_clientes_dedicados SET {col} = '' WHERE {col} = 'None' OR {col} IS NULL")
            
        # 2. Buscar IPs antigos para migrar
        cursor.execute("SELECT id, ip_privado FROM servidores_clientes_dedicados WHERE ip_privado LIKE '%Ext:%'")
        servidores = cursor.fetchall()
        
        migrados = 0
        for serv in servidores:
            id_serv = serv[0]
            ip_antigo = serv[1]
            
            ip_pub = ""
            porta = ""
            ip_priv = ""
            
            try:
                partes = ip_antigo.split('/')
                parte_ext = partes[0].replace("Ext:", "").strip()
                
                # Verifica se tem porta embutida no IP externo
                if ":" in parte_ext:
                    pub_split = parte_ext.split(":")
                    ip_pub = pub_split[0].strip()
                    porta = pub_split[1].strip()
                else:
                    ip_pub = parte_ext.strip()
                    
                ip_priv = partes[1].replace("Int:", "").strip()
                
                # Executa o UPDATE limpo
                cursor.execute("""
                    UPDATE servidores_clientes_dedicados 
                    SET ip_privado = %s, ip_publico = %s, porta = %s 
                    WHERE id = %s
                """, (ip_priv, ip_pub, porta, id_serv))
                
                migrados += 1
            except Exception as e:
                print(f"Não foi possível migrar automaticamente o Servidor ID {id_serv}. Detalhe: {e}")
                
        conexao.commit()
        print(f"Sucesso! {migrados} servidores antigos foram migrados para a nova estrutura.")
        
    except Exception as e:
        conexao.rollback()
        print(f"Erro durante a migração: {e}")
    finally:
        cursor.close()
        conexao.close()

if __name__ == '__main__':
    higienizar_banco()