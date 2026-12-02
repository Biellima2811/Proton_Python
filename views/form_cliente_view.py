import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from util.logger import LoggerAuditoria

try:
    from tkcalendar import DateEntry
except ImportError:
    pass


class FormClienteView:
    def __init__(
        self,
        root,
        tabela_atualizacao=None,
        cliente_id=None,
        somente_leitura=False,
        usuario_logado="Sistema",
    ):
        self.root = root
        self.tabela_atualizacao = tabela_atualizacao
        self.cliente_id = cliente_id
        self.somente_leitura = somente_leitura
        self.usuario_logado = usuario_logado

        self.janela = tk.Toplevel(self.root)
        self.janela.title('Cadastro Novo Cliente Dedicado')
        self.janela.geometry('1080x740')
        self.janela.configure(bg='#e9ecef')
        self.janela.grab_set()
        self.janela.focus_force()

        self.janela.update_idletasks()
        x = (self.janela.winfo_screenwidth() // 2) - (1080 // 2)
        y = (self.janela.winfo_screenheight() // 2) - (740 // 2)
        self.janela.geometry(f'+{x}+{y}')

        self.fonte_normal = ("Segoe UI", 10)
        self.fonte_negrito = ("Segoe UI", 9, "bold")
        self.fonte_titulo = ("Segoe UI", 18, "bold")
        self.branca_pura = "#ffffff"
        self.cinza_escuro = "#495057"

        # === Variáveis Aba 1: Dados Principais ===
        self.var_nome = tk.StringVar()
        self.var_cnpj_cpf = tk.StringVar()
        self.var_ambiente = tk.StringVar()
        self.var_vpn = tk.StringVar()
        self.var_ad = tk.StringVar()
        self.var_data = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))

        # === Variáveis Aba 2: Servidores ===
        self.var_serv_tipo = tk.StringVar()
        self.var_serv_hostname = tk.StringVar()
        self.var_serv_ip_privado = tk.StringVar()
        self.var_serv_ip_publico = tk.StringVar()
        self.var_serv_porta = tk.StringVar()
        self.var_serv_user = tk.StringVar()
        self.var_serv_pass = tk.StringVar()

        # === Variáveis Aba 3: SGBD ===
        self.var_sgbd = tk.StringVar()
        self.var_sgbd_versao = tk.StringVar()
        self.var_sgbd_user = tk.StringVar()
        self.var_sgbd_senha = tk.StringVar()
        self.var_sgbd_hqbird = tk.BooleanVar()

        # === Variáveis Aba 4: WebServices Dedicados ===
        self.v_w_mercado = tk.StringVar(value="Corporativo - Dedicado")
        self.v_w_int = tk.StringVar()
        self.v_w_serv = tk.StringVar()
        self.v_w_porta = tk.StringVar()
        self.v_w_soap = tk.StringVar()
        self.v_w_wsdl = tk.StringVar()
        self.v_w_str = tk.StringVar()
        self.v_w_usu = tk.StringVar()
        self.v_w_senha = tk.StringVar()

        self.construir_interface()
        self.configurar_menu_contexto()

        if self.cliente_id:
            self.carregar_dados_edicao()

        if self.somente_leitura:
            self.aplicar_somente_leitura()
        else:
            self.sugerir_proxima_porta_ws()

    def aplicar_somente_leitura(self):
        self.janela.title('Detalhes do Cliente Dedicado (Somente Leitura)')
        self.btn_salvar.grid_remove()
        self.btn_cancelar.config(text="Fechar Janela")

        def desativar_tudo(widget):
            for child in widget.winfo_children():
                if isinstance(child, (ttk.Treeview, ttk.Scrollbar)):
                    continue
                if child == self.btn_cancelar:
                    continue
                if isinstance(child, (tk.Entry, ttk.Entry)) and not isinstance(child, ttk.Combobox):
                    try:
                        child.config(state='readonly')
                    except tk.TclError:
                        pass
                else:
                    try:
                        child.config(state='disabled')
                    except tk.TclError:
                        pass
                desativar_tudo(child)

        desativar_tudo(self.aba_dados)
        desativar_tudo(self.aba_serv)
        desativar_tudo(self.aba_sgbd)
        desativar_tudo(self.aba_ws)

    def carregar_dados_edicao(self):
        from dao.cliente_dedicado_dao import ClienteDedicadoDAO
        dao = ClienteDedicadoDAO()
        cliente = dao.buscar_por_id(self.cliente_id)

        if cliente:
            self.janela.title(f'Editar Cliente Dedicado - {cliente["nome"]}')
            self.var_nome.set(cliente['nome'])
            self.var_cnpj_cpf.set(cliente['cnpj_cpf'])
            self.var_ambiente.set(cliente['ambiente'])
            self.var_vpn.set("Sim" if cliente['vpn'] else "Não")
            self.var_ad.set(cliente['ad'])

            self.var_sgbd.set(cliente.get('sgbd', ''))
            self.var_sgbd_versao.set(cliente.get('versao', ''))
            self.var_sgbd_user.set(cliente.get('usuario_banco', ''))
            self.var_sgbd_senha.set(cliente.get('senha_banco', ''))

            hqbird_valor = cliente.get('hqbird', 'Não')
            self.var_sgbd_hqbird.set(True if hqbird_valor == 'Sim' else False)

            for serv in dao.buscar_servidores(self.cliente_id):
                self.tabela_serv.insert('', 'end', values=(
                    serv['tipo'], serv['hostname'], serv['ip_privado'],
                    serv['ip_publico'], serv['porta'], serv['usuario'], serv['senha']
                ))

            for w in dao.buscar_webservices(self.cliente_id):
                self.tabela_webservices.insert(
                    '', 'end', values=tuple(col if col is not None else '' for col in w)
                )

    def configurar_menu_contexto(self):
        from util.menu_contexto import ativar_menu_contexto_global
        ativar_menu_contexto_global(self.root)

    def construir_interface(self):
        self.janela.rowconfigure(0, weight=1)
        self.janela.columnconfigure(0, weight=1)

        frame_bg = tk.Frame(self.janela, bg="#ffffff", bd=1, relief="solid")
        frame_bg.grid(row=0, column=0, sticky='nsew', padx=16, pady=16)
        frame_bg.columnconfigure(0, weight=1)
        frame_bg.rowconfigure(2, weight=1)

        tk.Label(
            frame_bg,
            text="Triagem e Cadastro de Clientes - Nuvem Dedicada",
            font=self.fonte_titulo,
            bg="#ffffff",
            fg="#212529"
        ).grid(row=0, column=0, sticky="w", padx=20, pady=(14, 0))

        tk.Label(
            frame_bg,
            text="Preencha as informações de dados principais, infraestrutura, SGBD e WebServices.",
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg="#6c757d"
        ).grid(row=1, column=0, sticky="w", padx=20, pady=(2, 12))

        self.notebook = ttk.Notebook(frame_bg)
        self.notebook.grid(row=2, column=0, sticky='nsew', padx=20)

        self.aba_dados = tk.Frame(self.notebook, bg="#ffffff")
        self.aba_serv = tk.Frame(self.notebook, bg="#ffffff")
        self.aba_sgbd = tk.Frame(self.notebook, bg="#ffffff")
        self.aba_ws = tk.Frame(self.notebook, bg="#ffffff")

        self.notebook.add(self.aba_dados, text='  Dados Principais  ')
        self.notebook.add(self.aba_serv, text='  Servidores / Infra  ')
        self.notebook.add(self.aba_sgbd, text='  SGBD  ')
        self.notebook.add(self.aba_ws, text='  WebServices  ')

        self.construir_aba_dados()
        self.construir_aba_servidores()
        self.construir_aba_sgbd()
        self.construir_aba_webservices()

        frame_botoes = tk.Frame(frame_bg, bg="#ffffff")
        frame_botoes.grid(row=3, column=0, sticky='e', padx=20, pady=14)

        self.btn_cancelar = tk.Button(
            frame_botoes,
            text='Cancelar',
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#dc3545",
            bd=1,
            relief="solid",
            cursor="hand2",
            command=self.janela.destroy
        )
        self.btn_cancelar.grid(row=0, column=0, padx=10, ipadx=15, ipady=4)

        self.btn_salvar = tk.Button(
            frame_botoes,
            text='Salvar Cadastro ✔',
            font=("Segoe UI", 10, "bold"),
            bg="#198754",
            fg="white",
            bd=0,
            cursor="hand2",
            command=self.salvar_cliente
        )
        self.btn_salvar.grid(row=0, column=1, ipadx=15, ipady=5)

    # ==========================================
    # ABA 1: DADOS PRINCIPAIS
    # ==========================================
    def construir_aba_dados(self):
        for c in range(3):
            self.aba_dados.columnconfigure(c, weight=1)

        tk.Label(self.aba_dados, text='Nome / Cliente:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=0, column=0, sticky='w', padx=20, pady=(20, 2))
        ttk.Entry(self.aba_dados, textvariable=self.var_nome, font=self.fonte_normal).grid(row=1, column=0, sticky='ew', padx=20, ipadx=4, ipady=4)

        tk.Label(self.aba_dados, text='CNPJ / CPF:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=0, column=1, sticky='w', padx=20, pady=(20, 2))
        ttk.Entry(self.aba_dados, textvariable=self.var_cnpj_cpf, font=self.fonte_normal).grid(row=1, column=1, sticky='ew', padx=20, ipadx=4, ipady=4)

        tk.Label(self.aba_dados, text="Data Cadastro:", font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=0, column=2, sticky="w", padx=20, pady=(20, 2))
        try:
            self.ent_data = DateEntry(self.aba_dados, textvariable=self.var_data, font=self.fonte_normal, date_pattern='dd/mm/yyyy', background='#0d6efd', foreground='white', borderwidth=2)
        except NameError:
            self.ent_data = ttk.Entry(self.aba_dados, textvariable=self.var_data, font=self.fonte_normal)
        self.ent_data.grid(row=1, column=2, sticky='w', padx=20, ipadx=4, ipady=4)

        tk.Label(self.aba_dados, text="Ambiente:", font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=2, column=0, sticky="w", padx=20, pady=(15, 2))
        cb_amb = ttk.Combobox(self.aba_dados, textvariable=self.var_ambiente, values=['Micro', 'Scaling', 'Dedicado'], font=self.fonte_normal)
        cb_amb.grid(row=3, column=0, sticky='ew', padx=20, ipady=4)

        tk.Label(self.aba_dados, text="Possui VPN:", font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=2, column=1, sticky="w", padx=20, pady=(15, 2))
        cb_vpn = ttk.Combobox(self.aba_dados, textvariable=self.var_vpn, values=['Sim', 'Não'], font=self.fonte_normal, state='readonly')
        cb_vpn.grid(row=3, column=1, sticky='ew', padx=20, ipady=4)

        tk.Label(self.aba_dados, text='Active Directory (AD):', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=4, column=0, sticky='w', padx=20, pady=(15, 2))
        cb_ad = ttk.Combobox(self.aba_dados, textvariable=self.var_ad, values=['Fortes Tecnologia', 'Autos.Sky', 'N/A'], font=self.fonte_normal)
        cb_ad.grid(row=5, column=0, sticky='ew', padx=20, ipady=4)

    # ==========================================
    # ABA 2: SERVIDORES / INFRA
    # ==========================================
    def construir_aba_servidores(self):
        self.aba_serv.columnconfigure(0, weight=1)
        self.aba_serv.rowconfigure(2, weight=1)

        tk.Label(
            self.aba_serv,
            text="Adicione Máquinas vinculadas a este cliente:",
            font=("Segoe UI", 11, "bold"),
            bg="#ffffff",
            fg="#212529"
        ).grid(row=0, column=0, sticky='w', padx=20, pady=(12, 8))

        frame_inputs = tk.Frame(self.aba_serv, bg='#ffffff')
        frame_inputs.grid(row=1, column=0, sticky='ew', padx=20)

        tk.Label(frame_inputs, text='Tipo:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=0, column=0, sticky='w', pady=(0, 2))
        cb_tipo = ttk.Combobox(frame_inputs, textvariable=self.var_serv_tipo, values=['APP', 'BD', 'Repositorio', 'APP e BD', 'APP Fortes RH', 'BD Fortes RH', 'RH'], font=self.fonte_normal, width=16)
        cb_tipo.grid(row=0, column=1, padx=(4, 12), ipady=3)

        tk.Label(frame_inputs, text='Hostname:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=0, column=2, sticky='w', pady=(0, 2))
        tk.Entry(frame_inputs, textvariable=self.var_serv_hostname, font=self.fonte_normal, width=22).grid(row=0, column=3, padx=(4, 12), ipady=3)

        self.btn_add = tk.Button(frame_inputs, text='+ Adicionar', font=("Segoe UI", 11, "bold"), bg="#0d6efd", fg="white", bd=0, cursor="hand2", command=self.adicionar_servidor)
        self.btn_add.grid(row=0, column=4, rowspan=3, sticky='ns', padx=8, pady=4, ipadx=10)

        tk.Label(frame_inputs, text='IP Privado:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=1, column=0, sticky='w', pady=(5, 2))
        tk.Entry(frame_inputs, textvariable=self.var_serv_ip_privado, font=self.fonte_normal, width=18).grid(row=1, column=1, padx=(4, 12), ipady=3, pady=(5, 0))

        tk.Label(frame_inputs, text='IP Público:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=1, column=2, sticky='w', pady=(5, 2))
        tk.Entry(frame_inputs, textvariable=self.var_serv_ip_publico, font=self.fonte_normal, width=22).grid(row=1, column=3, padx=(4, 12), ipady=3, pady=(5, 0))

        tk.Label(frame_inputs, text='Porta/RDP:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=2, column=0, sticky='w', pady=(5, 2))
        tk.Entry(frame_inputs, textvariable=self.var_serv_porta, font=self.fonte_normal, width=18).grid(row=2, column=1, padx=(4, 12), ipady=3, pady=(5, 0))

        tk.Label(frame_inputs, text='Usuário:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=2, column=2, sticky='w', pady=(5, 2))
        tk.Entry(frame_inputs, textvariable=self.var_serv_user, font=self.fonte_normal, width=22).grid(row=2, column=3, padx=(4, 12), ipady=3, pady=(5, 0))

        tk.Label(frame_inputs, text='Senha:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=3, column=0, sticky='w', pady=(5, 2))
        tk.Entry(frame_inputs, textvariable=self.var_serv_pass, font=self.fonte_normal, width=18).grid(row=3, column=1, padx=(4, 12), ipady=3, pady=(5, 8))

        colunas = ('Tipo', 'Hostname', 'IP Privado', 'IP Publico', 'Porta', 'Usuário de Rede', 'Senha de Acesso')
        self.tabela_serv = ttk.Treeview(self.aba_serv, columns=colunas, show='headings', selectmode='browse')
        self.tabela_serv.grid(row=2, column=0, sticky='nsew', padx=20, pady=10)

        larguras = [100, 140, 110, 110, 70, 120, 120]
        for i, col in enumerate(colunas):
            self.tabela_serv.heading(col, text=col)
            self.tabela_serv.column(col, width=larguras[i], anchor='center')

        scroll = ttk.Scrollbar(self.aba_serv, orient='vertical', command=self.tabela_serv.yview)
        self.tabela_serv.configure(yscrollcommand=scroll.set)
        scroll.grid(row=2, column=1, sticky='ns', pady=10)

        self.btn_del = tk.Button(self.aba_serv, text='- Remover Servidor Selecionado', font=("Segoe UI", 9, "bold"), bg="#dc3545", fg="white", bd=0, cursor="hand2", command=self.remover_servidor)
        self.btn_del.grid(row=3, column=0, sticky='w', padx=20, pady=(0, 12), ipadx=10, ipady=3)

    # ==========================================
    # ABA 3: SGBD
    # ==========================================
    def construir_aba_sgbd(self):
        self.aba_sgbd.columnconfigure(0, weight=1)
        self.aba_sgbd.columnconfigure(1, weight=1)

        tk.Label(self.aba_sgbd, text="Informações de Acesso ao Banco de Dados", font=("Segoe UI", 12, "bold"), bg="#ffffff", fg="#212529").grid(row=0, column=0, sticky='w', padx=20, pady=(15, 10))

        tk.Label(self.aba_sgbd, text='SGBD:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=1, column=0, sticky='w', padx=20, pady=(10, 2))
        cb_sgbd = ttk.Combobox(self.aba_sgbd, textvariable=self.var_sgbd, values=['Firebird', 'SQL Server', 'SQL'], font=self.fonte_normal)
        cb_sgbd.grid(row=2, column=0, sticky='ew', padx=20, ipady=4)

        tk.Label(self.aba_sgbd, text='Versão:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=1, column=1, sticky='w', padx=20, pady=(10, 2))
        cb_versao = ttk.Combobox(self.aba_sgbd, textvariable=self.var_sgbd_versao, values=['2.5', '3.0', '4.0', '5.0', '2012', '2014', '2016', '2019', '2022', 'Web - 2019', 'Web - 2022'], font=self.fonte_normal)
        cb_versao.grid(row=2, column=1, sticky='ew', padx=20, ipady=4)

        tk.Label(self.aba_sgbd, text='Usuário (USER):', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=3, column=0, sticky='w', padx=20, pady=(15, 2))
        ttk.Entry(self.aba_sgbd, textvariable=self.var_sgbd_user, font=self.fonte_normal).grid(row=4, column=0, sticky='ew', padx=20, ipadx=4, ipady=4)

        tk.Label(self.aba_sgbd, text='Senha:', font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro).grid(row=3, column=1, sticky='w', padx=20, pady=(15, 2))
        ttk.Entry(self.aba_sgbd, textvariable=self.var_sgbd_senha, font=self.fonte_normal).grid(row=4, column=1, sticky='ew', padx=20, ipadx=4, ipady=4)

        chk_hqbird = tk.Checkbutton(self.aba_sgbd, text="Possui HQBird", variable=self.var_sgbd_hqbird, font=self.fonte_negrito, bg="#ffffff", fg=self.cinza_escuro, activebackground="#ffffff")
        chk_hqbird.grid(row=5, column=0, sticky='w', padx=20, pady=(20, 0))

    # ==========================================
    # ABA 4: WEBSERVICES DEDICADOS (NOVA SEÇÃO)
    # ==========================================
    def construir_aba_webservices(self):
        self.aba_ws.rowconfigure(2, weight=1)
        self.aba_ws.columnconfigure(0, weight=1)

        frame_ws = tk.Frame(self.aba_ws, bg=self.branca_pura)
        frame_ws.grid(row=0, column=0, sticky='ew', padx=12, pady=10)
        for i in range(5):
            frame_ws.columnconfigure(i, weight=1)

        # Linha 0 e 1 (5 campos superiores)
        tk.Label(frame_ws, text="Mercado:", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=0, column=0, sticky='w', padx=5)
        ttk.Combobox(
            frame_ws,
            textvariable=self.v_w_mercado,
            values=['Corporativo - Dedicado', 'Contábil - Dedicado', 'Corporativo', 'Contábil'],
            font=self.fonte_normal
        ).grid(row=1, column=0, sticky='ew', padx=5, ipady=2)

        tk.Label(frame_ws, text="Integração (Ex: AC<>PONTO):", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=0, column=1, sticky='w', padx=5)
        ttk.Entry(frame_ws, textvariable=self.v_w_int, font=self.fonte_normal).grid(row=1, column=1, sticky='ew', padx=5, ipady=2)

        tk.Label(frame_ws, text="Servidor WS (IP/Host):", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=0, column=2, sticky='w', padx=5)
        ent_serv_ws = ttk.Entry(frame_ws, textvariable=self.v_w_serv, font=self.fonte_normal)
        ent_serv_ws.grid(row=1, column=2, sticky='ew', padx=5, ipady=2)
        ent_serv_ws.bind("<FocusOut>", lambda e: self.sugerir_proxima_porta_ws())

        tk.Label(frame_ws, text="Porta:", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=0, column=3, sticky='w', padx=5)
        ttk.Entry(frame_ws, textvariable=self.v_w_porta, font=self.fonte_normal).grid(row=1, column=3, sticky='ew', padx=5, ipady=2)

        tk.Label(frame_ws, text="Endereço SOAP:", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=0, column=4, sticky='w', padx=5)
        ttk.Entry(frame_ws, textvariable=self.v_w_soap, font=self.fonte_normal).grid(row=1, column=4, sticky='ew', padx=5, ipady=2)

        # Linha 2 e 3 (4 campos inferiores)
        tk.Label(frame_ws, text="Endereço WSDL:", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=2, column=0, columnspan=2, sticky='w', padx=5, pady=(10, 0))
        ttk.Entry(frame_ws, textvariable=self.v_w_wsdl, font=self.fonte_normal).grid(row=3, column=0, columnspan=2, sticky='ew', padx=5, ipady=2)

        tk.Label(frame_ws, text="String de Conexão BD - AC:", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=2, column=2, sticky='w', padx=5, pady=(10, 0))
        ttk.Entry(frame_ws, textvariable=self.v_w_str, font=self.fonte_normal).grid(row=3, column=2, sticky='ew', padx=5, ipady=2)

        tk.Label(frame_ws, text="Usuário BD (WS):", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=2, column=3, sticky='w', padx=5, pady=(10, 0))
        ttk.Entry(frame_ws, textvariable=self.v_w_usu, font=self.fonte_normal).grid(row=3, column=3, sticky='ew', padx=5, ipady=2)

        tk.Label(frame_ws, text="Senha BD (WS):", font=self.fonte_negrito, bg=self.branca_pura, fg=self.cinza_escuro).grid(row=2, column=4, sticky='w', padx=5, pady=(10, 0))
        ttk.Entry(frame_ws, textvariable=self.v_w_senha, font=self.fonte_normal).grid(row=3, column=4, sticky='ew', padx=5, ipady=2)

        # Barra do botão Adicionar WS
        frame_btn_ws = tk.Frame(self.aba_ws, bg=self.branca_pura)
        frame_btn_ws.grid(row=1, column=0, sticky='ew', padx=15)

        tk.Label(
            frame_btn_ws,
            text="Dica: A porta padrão 1024 (ou próxima livre no IP informado) é sugerida automaticamente.",
            font=("Segoe UI", 8),
            bg=self.branca_pura,
            fg="#6c757d"
        ).pack(side='left', pady=4)

        self.btn_add_ws = tk.Button(
            frame_btn_ws,
            text='+ Adicionar WS na tabela',
            bg="#0d6efd",
            fg="white",
            bd=0,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            command=self.adicionar_ws
        )
        self.btn_add_ws.pack(side='right', pady=4, ipadx=12, ipady=3)

        # Tabela Treeview de WebServices Dedicados
        colunas_ws = (
            'Mercado', 'Integração', 'Servidor WS', 'Porta',
            'SOAP', 'WSDL', 'Conexão DB', 'Usuário DB', 'Senha DB'
        )
        larguras_ws = [120, 100, 110, 60, 150, 140, 150, 85, 85]

        self.tabela_webservices = ttk.Treeview(
            self.aba_ws, columns=colunas_ws, show='headings', selectmode='browse'
        )
        self.tabela_webservices.grid(row=2, column=0, sticky='nsew', padx=15, pady=6)

        for i, col in enumerate(colunas_ws):
            self.tabela_webservices.heading(col, text=col)
            self.tabela_webservices.column(col, width=larguras_ws[i], anchor='center')

        scroll_ws = ttk.Scrollbar(self.aba_ws, orient='vertical', command=self.tabela_webservices.yview)
        self.tabela_webservices.configure(yscrollcommand=scroll_ws.set)
        scroll_ws.grid(row=2, column=1, sticky='ns', pady=6)

        self.btn_del_ws = tk.Button(
            self.aba_ws,
            text='- Remover Integração Selecionada',
            bg="#dc3545",
            fg="white",
            bd=0,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            command=self.remover_ws
        )
        self.btn_del_ws.grid(row=3, column=0, sticky='w', padx=15, pady=(2, 12), ipadx=10, ipady=3)

    def sugerir_proxima_porta_ws(self):
        if self.somente_leitura:
            return
        from dao.cliente_dedicado_dao import ClienteDedicadoDAO
        serv_atual = self.v_w_serv.get().strip()
        proxima_banco = ClienteDedicadoDAO().obter_proxima_porta_ws(servidor_ws=serv_atual, porta_padrao=1024)

        portas_tela = []
        for item_id in self.tabela_webservices.get_children():
            vals = self.tabela_webservices.item(item_id)['values']
            if len(vals) >= 4:
                serv_linha = str(vals[2]).strip()
                porta_linha = str(vals[3]).strip()
                if porta_linha.isdigit() and int(porta_linha) >= 1000:
                    if not serv_atual or serv_linha == serv_atual:
                        portas_tela.append(int(porta_linha))

        proxima = max(proxima_banco, max(portas_tela) + 1) if portas_tela else proxima_banco
        self.v_w_porta.set(str(proxima))

    def adicionar_ws(self):
        v = (
            self.v_w_mercado.get().strip(),
            self.v_w_int.get().strip(),
            self.v_w_serv.get().strip(),
            self.v_w_porta.get().strip(),
            self.v_w_soap.get().strip(),
            self.v_w_wsdl.get().strip(),
            self.v_w_str.get().strip(),
            self.v_w_usu.get().strip(),
            self.v_w_senha.get().strip(),
        )
        if not v[1]:
            messagebox.showwarning("Aviso", "Informe o nome da Integração (ex: AC<>PONTO).", parent=self.janela)
            return
        if not v[3] or not v[3].isdigit():
            messagebox.showwarning("Aviso", "Informe um número válido para a Porta.", parent=self.janela)
            return

        # Verifica duplicidade no mesmo Servidor WS na própria tela (exceto porta 80 CGI)
        if v[3] != "80":
            for item_id in self.tabela_webservices.get_children():
                vals = self.tabela_webservices.item(item_id)['values']
                if str(vals[2]).strip() == v[2] and str(vals[3]).strip() == v[3]:
                    messagebox.showwarning(
                        "Porta Duplicada",
                        f"A porta {v[3]} já foi adicionada para o servidor {v[2] or 'informado'}.",
                        parent=self.janela,
                    )
                    return

        from dao.cliente_dedicado_dao import ClienteDedicadoDAO
        if ClienteDedicadoDAO().porta_ws_em_uso(v[2], v[3], ignorar_cliente_id=self.cliente_id):
            messagebox.showwarning(
                "Porta em Uso",
                f"A porta {v[3]} já está vinculada a outro cliente no servidor {v[2]}.",
                parent=self.janela,
            )
            return

        self.tabela_webservices.insert('', 'end', values=v)
        for var in (self.v_w_int, self.v_w_soap, self.v_w_wsdl, self.v_w_str, self.v_w_usu, self.v_w_senha):
            var.set("")
        self.sugerir_proxima_porta_ws()

    def remover_ws(self):
        sel = self.tabela_webservices.selection()
        if sel:
            self.tabela_webservices.delete(sel)
            if not self.somente_leitura:
                self.sugerir_proxima_porta_ws()
        else:
            messagebox.showwarning("Aviso", "Selecione uma integração na tabela para remover.", parent=self.janela)

    def is_valid_ip(self, ip_str):
        return bool(ip_str and ip_str.strip())

    def adicionar_servidor(self):
        tipo = self.var_serv_tipo.get().strip()
        hostname = self.var_serv_hostname.get().strip()
        ip_privado = self.var_serv_ip_privado.get().strip()
        ip_publico = self.var_serv_ip_publico.strip() if hasattr(self.var_serv_ip_publico, 'strip') else self.var_serv_ip_publico.get().strip()
        porta = self.var_serv_porta.get().strip()
        user = self.var_serv_user.get().strip()
        senha = self.var_serv_pass.get().strip()

        if not tipo or not hostname:
            messagebox.showwarning('Aviso!', 'Preencha o Tipo e o Hostname.', parent=self.janela)
            return

        if not self.is_valid_ip(ip_privado) or not self.is_valid_ip(ip_publico):
            messagebox.showwarning('Aviso!', 'Os campos IP Privado e IP Público são obrigatórios. (Preencha "N/A" se não houver).', parent=self.janela)
            return

        if not user or not senha:
            messagebox.showwarning('Aviso!', 'Os campos Usuário e Senha são obrigatórios!', parent=self.janela)
            return

        self.tabela_serv.insert('', 'end', values=(tipo, hostname, ip_privado, ip_publico, porta, user, senha))

        self.var_serv_tipo.set("")
        self.var_serv_hostname.set("")
        self.var_serv_ip_privado.set("")
        self.var_serv_ip_publico.set("")
        self.var_serv_porta.set("")
        self.var_serv_user.set("")
        self.var_serv_pass.set("")

    def remover_servidor(self):
        selecionado = self.tabela_serv.selection()
        if selecionado:
            self.tabela_serv.delete(selecionado)
        else:
            messagebox.showwarning('Aviso', 'Selecione um servidor para remover.', parent=self.janela)

    def salvar_cliente(self):
        nome = self.var_nome.get().strip()
        cnpj = self.var_cnpj_cpf.get().strip()
        ambiente = self.var_ambiente.get().strip()
        vpn_str = self.var_vpn.get().strip()
        ad = self.var_ad.get().strip()

        sgbd = self.var_sgbd.get().strip()
        sgbd_versao = self.var_sgbd_versao.get().strip()
        sgbd_user = self.var_sgbd_user.get().strip()
        sgbd_senha = self.var_sgbd_senha.get().strip()
        sgbd_hqbird = "Sim" if self.var_sgbd_hqbird.get() else "Não"

        if not nome or not cnpj:
            messagebox.showwarning("Aviso", "O nome do cliente e CNPJ/CPF são obrigatórios.", parent=self.janela)
            self.notebook.select(self.aba_dados)
            return

        if not ambiente or not vpn_str:
            messagebox.showwarning("Aviso", "Os campos Ambiente e VPN são obrigatórios.", parent=self.janela)
            self.notebook.select(self.aba_dados)
            return

        if not ad:
            messagebox.showwarning("Aviso", "O campo AD (Active Directory) é obrigatório.", parent=self.janela)
            self.notebook.select(self.aba_dados)
            return

        qnt_serv = len(self.tabela_serv.get_children())
        qnt_ws = len(self.tabela_webservices.get_children())
        if qnt_serv == 0 and qnt_ws == 0 and not self.cliente_id:
            messagebox.showwarning(
                "Aviso",
                "Adicione pelo menos um servidor na aba 'Servidores / Infra' ou uma integração em 'WebServices'.",
                parent=self.janela,
            )
            self.notebook.select(self.aba_serv)
            return

        if not self.cliente_id or (sgbd and (sgbd_versao or sgbd_user or sgbd_senha)):
            if sgbd and not sgbd_versao:
                messagebox.showwarning('Aviso', 'O campo Versão do SGBD é obrigatório!', parent=self.janela)
                self.notebook.select(self.aba_sgbd)
                return
            if sgbd and (not sgbd_user or not sgbd_senha):
                messagebox.showwarning('Aviso', 'Os campos de Usuário e Senha do SGBD são obrigatórios!', parent=self.janela)
                self.notebook.select(self.aba_sgbd)
                return

        vpn = True if vpn_str == "Sim" else False

        from models.cliente_dedicado import ClienteDedicado
        from models.servidor_dedicado import ServidorDedicado
        from models.webservice_dedicado import WebServiceDedicado
        from dao.cliente_dedicado_dao import ClienteDedicadoDAO

        id_atual = self.cliente_id if self.cliente_id else 0
        cliente = ClienteDedicado(
            id_cliente=id_atual,
            cliente=nome,
            cnpj_cpf=cnpj,
            qnt_de_servs=qnt_serv,
            ad=ad,
            ambiente=ambiente,
            vpn=vpn,
        )
        cliente.sgbd = sgbd
        cliente.sgbd_versao = sgbd_versao
        cliente.sgbd_user = sgbd_user
        cliente.sgbd_senha = sgbd_senha
        cliente.sgbd_hqbird = sgbd_hqbird
        cliente.criado_por = self.usuario_logado

        lista_servidores = []
        for linha in self.tabela_serv.get_children():
            valores = self.tabela_serv.item(linha)['values']
            servidor = ServidorDedicado(
                tipo=str(valores[0]),
                hostname=str(valores[1]),
                ip_privado=str(valores[2]),
                ip_publico=str(valores[3]),
                usuario=str(valores[5]),
                senha=str(valores[6]),
            )
            servidor.porta = str(valores[4])
            lista_servidores.append(servidor)

        lista_ws = []
        for linha_ws in self.tabela_webservices.get_children():
            vals_w = self.tabela_webservices.item(linha_ws)['values']
            lista_ws.append(WebServiceDedicado(
                mercado=str(vals_w[0]),
                integracao=str(vals_w[1]),
                servidor_ws=str(vals_w[2]),
                porta=str(vals_w[3]),
                endereco_soap=str(vals_w[4]),
                endereco_wsdl=str(vals_w[5]),
                string_conexao_bd=str(vals_w[6]),
                usuario_bd=str(vals_w[7]),
                senha_bd=str(vals_w[8]),
            ))

        try:
            dao = ClienteDedicadoDAO()
            dao.salvar_com_servidores(cliente, lista_servidores, lista_ws=lista_ws)

            acao_log = "EDICAO_DEDICADO" if self.cliente_id else "CADASTRO_DEDICADO"
            LoggerAuditoria.registrar(
                self.usuario_logado,
                acao_log,
                f"Cliente dedicado '{nome}' (Servidores: {len(lista_servidores)}, WS: {len(lista_ws)})",
            )

            messagebox.showinfo("Sucesso", f"Cliente {nome} salvo com sucesso!", parent=self.janela)

            if self.tabela_atualizacao:
                self.tabela_atualizacao()

            self.janela.destroy()
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro ao salvar:\n{str(e)}", parent=self.janela)
