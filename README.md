# ⚡ Proton ERP — Cloud & Infrastructure Management

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter%20%2F%20ttkthemes-0d6efd?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Production%20Ready-198754?style=for-the-badge)

O **Proton ERP** é um sistema desktop corporativo desenvolvido em Python para centralizar a gestão de infraestrutura em nuvem, ambientes dedicados e compartilhados, instâncias FortesRH, controle transacional de cancelamentos, indicadores executivos (BI) e auditoria de operações em tempo real.

Projetado para substituir controles descentralizados em planilhas, o sistema garante integridade relacional via **PostgreSQL**, rastreabilidade ponta a ponta de ações técnicas e distribuição automatizada em rede corporativa.

---

## 📋 Índice

- [Principais Funcionalidades](#-principais-funcionalidades)
- [Arquitetura do Projeto](#-arquitetura-do-projeto)
- [Tecnologias e Dependências](#-tecnologias-e-dependências)
- [Configuração do Banco de Dados](#-configuração-do-banco-de-dados)
- [Instalação e Execução (Ambiente de Desenvolvimento)](#-instalação-e-execução-ambiente-de-desenvolvimento)
- [Build e Distribuição Corporativa (Auto-Updater)](#-build-e-distribuição-corporativa-auto-updater)
- [Segurança e Auditoria](#-segurança-e-auditoria)
- [Autor](#-autor)

---

## 🚀 Principais Funcionalidades

### 1. 📊 Dashboard de Inteligência (BI)
- **KPIs em Tempo Real:** Totalizadores instantâneos de Nuvem Dedicada (clientes e servidores), Nuvem Compartilhada (ativos, total e volume de usuários), Gestão FortesRH e Cancelamentos.
- **Cards Diários Interativos (*Drill-down*):** Indicadores clicáveis de **Cadastrados Hoje** e **Cancelamentos Hoje**, abrindo listagens consolidadas do dia com acesso direto à ficha detalhada em modo leitura.
- **Visão de Infraestrutura:** Gráficos de proporção por Mercado (Contábil / Corporativo) e distribuição de bancos hospedados por SGBD (Firebird, MSSQL, PostgreSQL), além da lista rápida dos últimos cancelamentos.

### 2. 🖥️ Nuvem Dedicada
- Gestão completa de clientes em ambientes exclusivos, controle de AD, VPN, SGBD e quantidade de servidores.
- Vinculação relacional (`1:N`) de múltiplos servidores por cliente (IP Público, IP Privado, Hostname, Função e Credenciais).

### 3. ☁️ Nuvem Compartilhada
- Cadastro estruturado em abas para gestão unificada do cliente:
  - **Dados Cadastrais:** Mercado, POD, Código AG, Pasta de Rede, Contato, Quantidade de Usuários e Sistemas.
  - **Bancos de Dados:** Registro de instâncias, caminhos de conexão, versão e credenciais.
  - **Usuários Nuvem:** Controle de acessos e perfis vinculados ao cliente.
  - **WebServices:** Gestão de integrações SOAP/WSDL com **cálculo automático da próxima porta disponível** no banco de dados e validação contra conflitos de portas.

### 4. 👥 Gestão FortesRH
- Alternância dinâmica de visualização e formulários entre ambientes **Dedicado** e **Compartilhado**.
- Controle de URLs de acesso, Load Balance, IPs, servidor de aplicação, pasta web e credenciais de banco.

### 5. 🚫 Clientes Cancelados (Fluxo Transacional)
- **Importação Inteligente da Base Ativa:** Pesquisa rápida que localiza o cliente nas bases Dedicada ou Compartilhada e preenche automaticamente todos os dados cadastrais e técnicos.
- **Sincronização Automática:** Ao registrar o cancelamento de um cliente da Nuvem Compartilhada, o sistema atualiza automaticamente o status de origem para `Desativado` na mesma transação SQL (`ACID`).
- Controle de fases (*Tempo de Segurança* vs. *Desativado Total*), janelas de datas com calendário interativo, número de chamado e captura automática do técnico responsável logado.

### 6. ⚙️ Configurações, Usuários e Auditoria
- **Controle de Acesso Baseado em Perfis (RBAC):** Perfis `MASTER`, `N2` e `TECNICO`.
- **Gestão de Usuários (`MASTER`):** Criação, edição, bloqueio (`ATIVO`/`INATIVO`), verificação de status de criptografia (`Bcrypt`) e redefinição de senhas.
- **Logs de Auditoria:** Consulta centralizada e filtrável em tempo real de todas as ações executadas no sistema.

### 7. 🔄 Inicialização Diagnóstica (*Splash Screen*) e Instalador Oficial
- **Splash Screen:** Valida integridade de pacotes/recursos locais e testa a conectividade com o PostgreSQL antes de exibir a tela de login, abrindo o configurador de conexão automaticamente caso necessário.
- **Instalador e Atualizador Gráfico:** Utilitário independente com barra de progresso e log em tempo real que espelha atualizações a partir do servidor de rede para a máquina local (`C:\Proton_ERP`), preservando preferências locais e criando atalho na Área de Trabalho.

---

## 🏗️ Arquitetura do Projeto

O projeto segue o padrão **MVC / DAO (Data Access Object)**, separando regras de interface gráfica, modelos de domínio e persistência SQL:

```text
Proton_Python/
├── dao/                          # Camada de persistência e consultas SQL (PostgreSQL)
│   ├── auditoria_dao.py
│   ├── cliente_cancelado_dao.py
│   ├── cliente_compartilhado_dao.py
│   ├── cliente_dedicado_dao.py
│   ├── dashboard_dao.py
│   ├── fortes_rh_dao.py
│   └── usuario_dao.py
├── models/                       # Entidades e objetos de domínio
│   ├── banco_compartilhado.py
│   ├── cliente_cancelado.py
│   ├── cliente_compartilhado.py
│   ├── cliente_dedicado.py
│   ├── fortes_rh.py
│   ├── servidor_dedicado.py
│   ├── usuario.py
│   ├── usuario_compartilhado.py
│   └── webservice_compartilhado.py
├── util/                         # Utilitários transversais e infraestrutura
│   ├── caminhos.py               # Resolução segura de diretórios (Dev e PyInstaller)
│   ├── database.py               # Pool/Conexão PostgreSQL e leitura de .properties
│   ├── estilo_tabela.py          # Estilização global e Zebra Striping para Treeview
│   ├── logger.py                 # Motor de auditoria dupla (Arquivo Local + Banco)
│   └── seguranca.py              # Hashing e verificação de senhas com Bcrypt
├── views/                        # Interfaces gráficas (Tkinter / ttk)
│   ├── form_cancelado_view.py
│   ├── form_cliente_view.py
│   ├── form_compartilhado_view.py
│   ├── form_config_banco_view.py
│   ├── form_fortesrh_view.py
│   ├── form_usuario_view.py
│   ├── login_view.py
│   ├── main_view.py
│   └── splash_view.py
├── images/
│   └── icone.png                 # Identidade visual do sistema
├── Update.sql                    # Script DDL consolidado + Migrações idempotentes
├── instalador_proton.py          # Instalador e Auto-Updater gráfico para estações
└── main.py                       # Ponto de entrada principal da aplicação
```

---

## 🛠️ Tecnologias e Dependências

- **Linguagem:** Python 3.12+
- **Banco de Dados:** PostgreSQL 15+
- **Interface Gráfica:** `tkinter`, `ttk`, `ttkthemes` (tema `vista`), `tkcalendar`
- **Driver SQL:** `psycopg2` / `psycopg2-binary`
- **Criptografia:** `bcrypt`
- **Empacotamento:** `pyinstaller`

---

## 🗄️ Configuração do Banco de Dados

1. Crie um banco de dados no PostgreSQL chamado `proton`:
   ```sql
   CREATE DATABASE proton;
   ```
2. Execute o script consolidado **`Update.sql`** no banco criado.
   - O script cria todas as tabelas relacionais, chaves estrangeiras (`ON DELETE CASCADE`), índices de performance e dados iniciais.
   - Inclui blocos `DO $$ ... END $$;` seguros e idempotentes, permitindo reexecução em bancos existentes sem perda de dados.

---

## 💻 Instalação e Execução (Ambiente de Desenvolvimento)

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/seu-usuario/proton-erp.git
   cd proton-erp
   ```

2. **Crie e ative um ambiente virtual:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Instale as dependências necessárias:**
   ```bash
   pip install psycopg2-binary bcrypt ttkthemes tkcalendar pyinstaller
   ```

4. **Execute a aplicação:**
   ```bash
   python main.py
   ```
   > Na primeira execução, a *Splash Screen* solicitará os dados do servidor PostgreSQL e gravará o arquivo local `config_banco.properties` automaticamente.

---

## 📦 Build e Distribuição Corporativa (Auto-Updater)

O Proton ERP utiliza empacotamento dividido para facilitar atualizações contínuas na rede sem bloqueio de arquivos (`.dll`/`.exe`) pelo Windows:

### 1. Compilar a Aplicação Principal (`--onedir`)
```powershell
pyinstaller --noconfirm --onedir --windowed --name "Proton" --icon "images/icone.png" --add-data "images;images" --hidden-import "babel.numbers" main.py
```

### 2. Compilar o Instalador / Atualizador Oficial (`--onefile`)
```powershell
pyinstaller --noconfirm --onefile --windowed --name "Instalador_Proton" --icon "images/icone.png" --add-data "images;images" instalador_proton.py
```

### 3. Estrutura do Diretório de Rede
```text
\\SERVIDOR\Proton_ERP\
├── Instalador_Proton.exe      # Executado pelos usuários (cria atalho e sincroniza)
├── Atual\                     # Conteúdo gerado em dist\Proton\ (somente leitura)
└── Releases_Historico\        # Pacotes .zip de versões anteriores para rollback
```
Ao executar o `Instalador_Proton.exe`, a estação sincroniza apenas os arquivos novos ou modificados para `C:\Proton_ERP`, preservando intactos os arquivos locais do operador (`ultimo_acesso.txt`, `auditoria_proton.log` e `config_banco.properties`).

---

## 🔐 Segurança e Auditoria

- **Senhas de Usuários:** Armazenadas com *salt* e hash irreversível via **Bcrypt**.
- **Credenciais Locais de Banco:** Ofuscadas automaticamente em Base64 (`ENC:...`) no arquivo `config_banco.properties`.
- **Modo Somente Leitura Seguro:** Telas de detalhamento bloqueiam edições mantendo a seleção e cópia rápida de dados técnicos (`Ctrl+C` e menu de contexto).
- **Auditoria Dupla (Fail-safe):** Todas as operações críticas (`LOGIN`, `LOGOFF`, `CADASTRO`, `EDICAO`, `EXCLUSAO`, `CANCELAMENTO`, `ALTERAR_SENHA`) são registradas simultaneamente na tabela `logs_auditoria` do PostgreSQL e no arquivo local `auditoria_proton.log`.

---

## 👨‍💻 Autor

Desenvolvido por **Gabriel Levi**  
© 2026 — Todos os direitos reservados.