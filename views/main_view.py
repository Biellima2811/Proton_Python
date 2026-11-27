import tkinter as tk
from tkinter import ttk, messagebox

class MainView:
    def __init__(self, root, usuario):
        self.root = root
        self.usuario = usuario
        self.root.title('Proton - Gestão de Infraestrutura')
        self.root.geometry('1200x700')
        self.root.configure(bg='#f4f6f9')
        
        try:
            self.root.state('zoomed')
        except:
            pass
        # Cores padronizada
        self.branco_gelo = '#f8f9fa'
        self.cinza_carvao = '#212529'
            
        self.estilos = ttk.Style()
        self.estilos.configure("Menu.TButton", font=("Segoe UI", 11, "bold"), padding=10)
        self.estilos.configure("Titulo.TLabel", font=("Segoe UI", 22, "bold"), background="#f4f6f9", foreground=self.cinza_carvao)

        self.construir_interface()

    def construir_interface(self):
        self.root.rowconfigure(0, weight=0) 
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(0, weight=1)

        # 1. CABEÇALHO (Top Bar)
        frame_topo = tk.Frame(self.root, bg='#1e2229', height=40)
        frame_topo.grid(row=0, column=0, sticky='nsew')
        frame_topo.columnconfigure(0, weight=1) 
        frame_topo.columnconfigure(1, weight=0) 
        frame_topo.columnconfigure(2, weight=0) 
        frame_topo.rowconfigure(0, weight=1)
        
        lbl_status = tk.Label(frame_topo, text="●", bg="#1e2229", fg="#20c997", font=("Segoe UI", 14))
        lbl_status.grid(row=0, column=1, padx=(20, 5))
        
        lbl_sessao = tk.Label(frame_topo, text=f'Sessão Ativa: {self.usuario.username}', bg="#1e2229", fg="white", font=("Segoe UI", 10, "bold"))
        lbl_sessao.grid(row=0, column=2, sticky="w")
        
        btn_sair = tk.Button(frame_topo, text="Sair / Logoff", bg="#dc3545", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", command=self.fazer_logoff)
        btn_sair.grid(row=0, column=3, padx=(20, 20), pady=5, sticky='e')

        # 2. CORPO (Menu Lateral e Área Central)
        frame_corpo = tk.Frame(self.root, bg=self.branco_gelo)
        frame_corpo.grid(row=1, column=0, sticky='nsew')
        frame_corpo.rowconfigure(0, weight=1)
        frame_corpo.columnconfigure(0, weight=0, minsize=240)
        frame_corpo.columnconfigure(1, weight=1) 

        # --- MENU LATERAL (Sidebar) ---
        frame_menu = tk.Frame(frame_corpo, bg='#0b0e14')
        frame_menu.grid(row=0, column=0, sticky='nsew')
        frame_menu.columnconfigure(0, weight=1)
        
        lbl_logo_menu = tk.Label(frame_menu, text='Proton', bg="#0b0e14", fg="white", font=("Segoe UI", 20, "bold"))
        lbl_logo_menu.grid(row=0, column=0, pady=(20,30))
        
        self.criar_botao_menu(frame_menu, 'Dashboard (BI)', 1, self.abrir_dashboard)
        self.criar_botao_menu(frame_menu, 'Nuvem Dedicada', 2, self.abrir_dedicados)
        self.criar_botao_menu(frame_menu, 'Nuvem Compartilhada', 3, self.abrir_compartilhados)
        self.criar_botao_menu(frame_menu, 'Gestao FortesRH', 4, self.abrir_fortesrh)
        self.criar_botao_menu(frame_menu, 'Clientes Cancelados', 5, self.abrir_cancelamentos)
        self.criar_botao_menu(frame_menu, 'Configurações', 6, self.abrir_configuracoes)

        # --- ÁREA CENTRAL (Content) ---
        self.area_central = tk.Frame(frame_corpo, bg=self.branco_gelo)
        self.area_central.grid(row=0, column=1, sticky='nsew', padx=30, pady=30)
        self.area_central.rowconfigure(0, weight=1)
        self.area_central.columnconfigure(0, weight=1)
        
        self.abrir_dashboard()

    def criar_botao_menu(self, pai, texto, linha, comando):
        btn = ttk.Button(pai, text=texto, style="Menu.TButton", command=comando)
        btn.grid(row=linha, column=0, sticky='ew', padx=10, pady=2)

    def limpar_area_central(self):
        for widget in self.area_central.winfo_children():
            widget.destroy()

    # --- Controladores das Abas ---
    def abrir_dashboard(self):
        self.limpar_area_central()
        ttk.Label(self.area_central, text="Dashboard de Inteligência (BI)", style="Titulo.TLabel").grid(row=0, column=0, sticky="nw")
        
    def abrir_dedicados(self):
        self.limpar_area_central()
        
        ttk.Label(self.area_central, text="Módulo: Clientes Dedicados", style="Titulo.TLabel").grid(row=0, column=0, sticky="nw", pady=(0, 15))
        
        frame_ferramentas = tk.Frame(self.area_central, bg=self.branco_gelo)
        frame_ferramentas.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        self.var_pesquisa = tk.StringVar()
        ent_pesquisa = ttk.Entry(frame_ferramentas, textvariable=self.var_pesquisa, width=50, font=("Segoe UI", 11))
        ent_pesquisa.grid(row=0, column=0, padx=(0, 10))
        
        texto_dica = 'Pesquise por Nome do Cliente, CNPJ/CPF...'
        ent_pesquisa.insert(0, texto_dica)
        ent_pesquisa.config(foreground='gray')
        
        def on_focus_in(event):
            if ent_pesquisa.get() == texto_dica:
                ent_pesquisa.delete(0, 'end')
                ent_pesquisa.config(foreground='black')
                
        def on_focus_out(event):
            if ent_pesquisa.get() == '':
                ent_pesquisa.insert(0, texto_dica)
                ent_pesquisa.config(foreground='gray')
                
        ent_pesquisa.bind('<FocusIn>', on_focus_in)
        ent_pesquisa.bind('<FocusOut>', on_focus_out)
        # BIND MAGICO: Ao largar qualquer tecla na caixa de texto, ativa a busca!
        ent_pesquisa.bind('<KeyRelease>', lambda e: self.buscar_dedicado())
        
        # O botão continua a existir se preferir clicar
        btn_buscar = ttk.Button(frame_ferramentas, text="🔍 Buscar", command=self.buscar_dedicado)
        btn_buscar.grid(row=0, column=1, padx=(0, 20))
        
        btn_novo = ttk.Button(frame_ferramentas, text="+ Cadastrar Novo", command=self.novo_dedicado)
        btn_novo.grid(row=0, column=2, padx=5)
        
        btn_editar = ttk.Button(frame_ferramentas, text="Editar Dados", command=self.editar_dedicado)
        btn_editar.grid(row=0, column=3, padx=5)
        
        btn_excluir = tk.Button(frame_ferramentas, text="Deletar", bg="#dc3545", fg="white", relief="flat", command=self.deletar_dedicado)
        btn_excluir.grid(row=0, column=4, padx=5, ipady=3, ipadx=5)
        
        colunas = ('ID', 'Cliente', 'CNPJ/CPF', 'Servidores', 'AD', 'Ambiente', 'VPN')
        self.tabela_dedicado = ttk.Treeview(self.area_central, columns=colunas, show='headings', selectmode='browse')
        self.tabela_dedicado.grid(row=2, column=0, sticky='nsew')
        
        larguras = [50, 300, 150, 80, 150, 100, 50] 
        for i, col in enumerate(colunas):
            self.tabela_dedicado.heading(col, text=col)
            self.tabela_dedicado.column(col, width=larguras[i], anchor='center')
            
        scrollbar = ttk.Scrollbar(self.area_central, orient='vertical', command=self.tabela_dedicado.yview)
        self.tabela_dedicado.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=2, column=1, sticky='ns')
        
        self.area_central.rowconfigure(0, weight=0)
        self.area_central.rowconfigure(1, weight=0)
        self.area_central.rowconfigure(2, weight=1)
        
        self.carregar_tabela_dedicados()

    def carregar_tabela_dedicados(self):
        for item in self.tabela_dedicado.get_children():
            self.tabela_dedicado.delete(item)
            
        from dao.cliente_dedicado_dao import ClienteDedicadoDAO
        try:
            dao = ClienteDedicadoDAO()
            lista_clientes = dao.listar_todos()
            for c in lista_clientes:
                vpn_formatado = 'Sim' if c.vpn else 'Não'
                nome_cliente = c.cliente if c.cliente else "Sem Nome"
                cnpj_cpf = c.cnpj_cpf if c.cnpj_cpf else "N/A"
                qnt_servs = c.qnt_de_servs if c.qnt_de_servs is not None else 0
                ad = c.ad if c.ad else "N/A"
                ambiente = c.ambiente if c.ambiente else "N/A"
                self.tabela_dedicado.insert("", "end", values=(
                    c.id, nome_cliente, cnpj_cpf, qnt_servs, ad, ambiente, vpn_formatado
                ))
        except Exception as e:
            from util.logger import LoggerAuditoria
            LoggerAuditoria.erro(f"Erro ao carregar tabela de dedicados: {e}")
            messagebox.showerror("Erro", "Não foi possível carregar os dados do banco.")

    def abrir_compartilhados(self):
        self.limpar_area_central()
        ttk.Label(self.area_central, text="Módulo: Clientes Compartilhados", style="Titulo.TLabel").grid(row=0, column=0, sticky="nw")
    
    # ==========================================================
    # MÓDULO: GESTÃO FORTESRH
    # ==========================================================
    def abrir_fortesrh(self):
        self.limpar_area_central()

        ttk.Label(
            self.area_central,
            text='Módulo: Gestão FortesRH',
            style='Titulo.TLabel'
        ).grid(row=0, column=0, sticky='nw', pady=(0, 15))

        frame_ferramentas = tk.Frame(self.area_central, bg='#f8f9fa')
        frame_ferramentas.grid(row=1, column=0, sticky='ew', pady=(0, 10))

        # Seletor de Ambiente (Dedicado / Compartilhado)
        tk.Label(
            frame_ferramentas,
            text='Ambiente:',
            font=('Segoe UI', 10, 'bold'),
            bg='#f8f9fa',
            fg='#212529'
        ).grid(row=0, column=0, padx=(0, 5))

        self.var_ambiente_rh = tk.StringVar(value='Dedicado')
        cb_ambiente_rh = ttk.Combobox(
            frame_ferramentas,
            textvariable=self.var_ambiente_rh,
            values=['Dedicado', 'Compartilhado'],
            state='readonly',
            width=15,
            font=('Segoe UI', 10)
        )
        cb_ambiente_rh.grid(row=0, column=1, padx=(0, 15))
        cb_ambiente_rh.bind('<<ComboboxSelected>>', lambda e: self.reconstruir_tabela_fortesrh())

        # Barra de pesquisa
        self.var_pesquisa_rh = tk.StringVar()
        ent_pesquisa_rh = ttk.Entry(
            frame_ferramentas,
            textvariable=self.var_pesquisa_rh,
            width=38,
            font=('Segoe UI', 11)
        )
        ent_pesquisa_rh.grid(row=0, column=2, padx=(0, 10))

        texto_dica_rh = 'Pesquise por Cliente, CNPJ/CPF ou URL...'
        ent_pesquisa_rh.insert(0, texto_dica_rh)
        ent_pesquisa_rh.config(foreground='gray')

        def on_focus_in_rh(event):
            if ent_pesquisa_rh.get() == texto_dica_rh:
                ent_pesquisa_rh.delete(0, 'end')
                ent_pesquisa_rh.config(foreground='black')

        def on_focus_out_rh(event):
            if ent_pesquisa_rh.get() == '':
                ent_pesquisa_rh.insert(0, texto_dica_rh)
                ent_pesquisa_rh.config(foreground='gray')

        ent_pesquisa_rh.bind('<FocusIn>', on_focus_in_rh)
        ent_pesquisa_rh.bind('<FocusOut>', on_focus_out_rh)
        ent_pesquisa_rh.bind('<KeyRelease>', lambda e: self.buscar_fortesrh())

        ttk.Button(frame_ferramentas, text='🔍 Buscar', command=self.buscar_fortesrh).grid(row=0, column=3, padx=(0, 15))
        ttk.Button(frame_ferramentas, text='+ Cadastrar Novo', command=self.novo_fortesrh).grid(row=0, column=4, padx=5)
        ttk.Button(frame_ferramentas, text='Detalhar Cliente', command=self.detalhar_fortesrh).grid(row=0, column=5, padx=5)
        ttk.Button(frame_ferramentas, text='Editar Dados', command=self.editar_fortesrh).grid(row=0, column=6, padx=5)
        tk.Button(
            frame_ferramentas,
            text='Deletar',
            bg='#dc3545',
            fg='white',
            relief='flat',
            command=self.deletar_fortesrh
        ).grid(row=0, column=7, padx=5, ipady=3, ipadx=5)

        # Container da tabela (para poder trocar as colunas dinamicamente)
        self.frame_tabela_rh = tk.Frame(self.area_central, bg='#f8f9fa')
        self.frame_tabela_rh.grid(row=2, column=0, sticky='nsew')
        self.frame_tabela_rh.rowconfigure(0, weight=1)
        self.frame_tabela_rh.columnconfigure(0, weight=1)

        self.area_central.rowconfigure(0, weight=0)
        self.area_central.rowconfigure(1, weight=0)
        self.area_central.rowconfigure(2, weight=1)

        self.reconstruir_tabela_fortesrh()

    def reconstruir_tabela_fortesrh(self):
        for widget in self.frame_tabela_rh.winfo_children():
            widget.destroy()

        ambiente = self.var_ambiente_rh.get()
        if ambiente == 'Dedicado':
            colunas = ('ID', 'Data Criação', 'Cliente', 'Link de Acesso', 'Load Balance', 'IP LB', 'Versão 2.0')
            larguras = [50, 100, 260, 240, 100, 120, 100]
        else:
            colunas = ('ID', 'Status', 'Data Inclusão', 'Razão Social', 'CNPJ/CPF', 'Servidor APP', 'Banco de Dados', 'URL')
            larguras = [50, 90, 100, 230, 130, 110, 120, 180]

        self.tabela_rh = ttk.Treeview(self.frame_tabela_rh, columns=colunas, show='headings', selectmode='browse')
        self.tabela_rh.grid(row=0, column=0, sticky='nsew')

        for i, col in enumerate(colunas):
            self.tabela_rh.heading(col, text=col)
            self.tabela_rh.column(col, width=larguras[i], minwidth=larguras[i], anchor='center')

        scrollbar = ttk.Scrollbar(self.frame_tabela_rh, orient='vertical', command=self.tabela_rh.yview)
        self.tabela_rh.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=0, column=1, sticky='ns')

        scrollbar_horizontal = ttk.Scrollbar(self.frame_tabela_rh, orient='horizontal', command=self.tabela_rh.xview)
        self.tabela_rh.configure(xscrollcommand=scrollbar_horizontal.set)
        scrollbar_horizontal.grid(row=1, column=0, sticky='we')

        self.carregar_tabela_fortesrh()

    def _inserir_linhas_fortesrh(self, lista_registros):
        ambiente = self.var_ambiente_rh.get()
        for r in lista_registros:
            if ambiente == 'Dedicado':
                self.tabela_rh.insert('', 'end', values=(
                    r.id, r.data_criacao, r.cliente, r.url_acesso,
                    r.load_balance, r.ip_load_balance, r.versao
                ))
            else:
                self.tabela_rh.insert('', 'end', values=(
                    r.id, r.status, r.data_criacao, r.cliente,
                    r.cnpj_cpf, r.servidor_app, r.banco_dados, r.url_acesso
                ))

    def carregar_tabela_fortesrh(self):
        for item in self.tabela_rh.get_children():
            self.tabela_rh.delete(item)

        from dao.fortes_rh_dao import FortesRHDAO
        try:
            dao = FortesRHDAO()
            lista = dao.listar_por_ambiente(self.var_ambiente_rh.get())
            self._inserir_linhas_fortesrh(lista)
        except Exception as e:
            from util.logger import LoggerAuditoria
            LoggerAuditoria.erro(f'Erro ao carregar tabela FortesRH: {e}')
            messagebox.showerror('Erro', 'Não foi possível carregar os dados do FortesRH.')

    def buscar_fortesrh(self):
        termo = self.var_pesquisa_rh.get().strip()
        texto_dica = 'Pesquise por Cliente, CNPJ/CPF ou URL...'

        if termo == texto_dica or termo == '':
            self.carregar_tabela_fortesrh()
        else:
            for item in self.tabela_rh.get_children():
                self.tabela_rh.delete(item)

            from dao.fortes_rh_dao import FortesRHDAO
            try:
                dao = FortesRHDAO()
                lista = dao.buscar_por_termo(termo, self.var_ambiente_rh.get())
                self._inserir_linhas_fortesrh(lista)
            except Exception as e:
                messagebox.showerror('Erro', f'Erro na pesquisa FortesRH:\n{e}')

    def novo_fortesrh(self):
        """Pergunta ao usuário qual tipo de ambiente deseja cadastrar antes de abrir o formulário."""
        popup = tk.Toplevel(self.root)
        popup.title('Selecionar Tipo de Ambiente')
        popup.geometry('380x160')
        popup.configure(bg='#ffffff')
        popup.grab_set()
        popup.focus_force()

        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (380 // 2)
        y = (popup.winfo_screenheight() // 2) - (160 // 2)
        popup.geometry(f'+{x}+{y}')

        tk.Label(
            popup,
            text='Qual ambiente FortesRH deseja cadastrar?',
            font=('Segoe UI', 11, 'bold'),
            bg='#ffffff',
            fg='#212529'
        ).pack(pady=(25, 20))

        frame_opcoes = tk.Frame(popup, bg='#ffffff')
        frame_opcoes.pack()

        def abrir_form(tipo):
            popup.destroy()
            self.var_ambiente_rh.set(tipo)
            self.reconstruir_tabela_fortesrh()
            from views.form_fortesrh_view import FormFortesRHView
            FormFortesRHView(
                self.root,
                tipo_ambiente=tipo,
                tabela_atualizacao=self.carregar_tabela_fortesrh,
                usuario_logado=self.usuario.username
            )

        tk.Button(
            frame_opcoes,
            text='Dedicado',
            font=('Segoe UI', 10, 'bold'),
            bg='#0d6efd',
            fg='white',
            bd=0,
            cursor='hand2',
            width=14,
            command=lambda: abrir_form('Dedicado')
        ).grid(row=0, column=0, padx=10, ipady=6)

        tk.Button(
            frame_opcoes,
            text='Compartilhado',
            font=('Segoe UI', 10, 'bold'),
            bg='#198754',
            fg='white',
            bd=0,
            cursor='hand2',
            width=14,
            command=lambda: abrir_form('Compartilhado')
        ).grid(row=0, column=1, padx=10, ipady=6)

    def detalhar_fortesrh(self):
        selecionado = self.tabela_rh.selection()
        if not selecionado:
            messagebox.showwarning('Aviso', 'Selecione um registro na tabela para detalhar.')
            return
        id_reg = self.tabela_rh.item(selecionado)['values'][0]

        from views.form_fortesrh_view import FormFortesRHView
        FormFortesRHView(
            self.root,
            tipo_ambiente=self.var_ambiente_rh.get(),
            tabela_atualizacao=None,
            registro_id=id_reg,
            somente_leitura=True
        )

    def editar_fortesrh(self):
        selecionado = self.tabela_rh.selection()
        if not selecionado:
            messagebox.showwarning('Aviso', 'Selecione um registro na tabela para editar.')
            return
        id_reg = self.tabela_rh.item(selecionado)['values'][0]

        from views.form_fortesrh_view import FormFortesRHView
        FormFortesRHView(
            self.root,
            tipo_ambiente=self.var_ambiente_rh.get(),
            tabela_atualizacao=self.carregar_tabela_fortesrh,
            registro_id=id_reg,
            usuario_logado=self.usuario.username
        )

    def deletar_fortesrh(self):
        selecionado = self.tabela_rh.selection()
        if not selecionado:
            messagebox.showwarning('Aviso', 'Selecione um registro na tabela para deletar.')
            return

        valores = self.tabela_rh.item(selecionado)['values']
        id_reg = valores[0]
        nome = valores[2] if self.var_ambiente_rh.get() == 'Dedicado' else valores[3]

        if messagebox.askyesno('Confirmar Exclusão', f"Deseja realmente excluir o registro FortesRH de '{nome}'?"):
            from dao.fortes_rh_dao import FortesRHDAO
            try:
                dao = FortesRHDAO()
                dao.deletar(id_reg)
                messagebox.showinfo('Sucesso', 'Registro excluído com sucesso.')
                self.carregar_tabela_fortesrh()
            except Exception as e:
                messagebox.showerror('Erro', f'Erro ao excluir registro:\n{e}')



    def abrir_cancelamentos(self):
        self.limpar_area_central()
        ttk.Label(self.area_central, text="Módulo: Cancelamentos", style="Titulo.TLabel").grid(row=0, column=0, sticky="nw")
        
    def abrir_configuracoes(self):
        self.limpar_area_central()
        ttk.Label(self.area_central, text="Configurações e Infraestrutura", style="Titulo.TLabel").grid(row=0, column=0, sticky="nw")

    def fazer_logoff(self):
        if messagebox.askyesno("Sair", "Deseja realmente encerrar a sessão?"):
            for widget in self.root.winfo_children():
                widget.destroy()
            from views.login_view import LoginView
            LoginView(self.root)

    # ----------------------------------------------
    # AÇÕES DO MÓDULO: CLIENTES DEDICADOS
    # ----------------------------------------------
    def buscar_dedicado(self):
        termo = self.var_pesquisa.get().strip()
        texto_dica = 'Pesquise por Nome do Cliente, CNPJ/CPF...'
        
        if termo == texto_dica or termo == "":
            self.carregar_tabela_dedicados()
        else:
            for item in self.tabela_dedicado.get_children():
                self.tabela_dedicado.delete(item)
            from dao.cliente_dedicado_dao import ClienteDedicadoDAO
            try:
                dao = ClienteDedicadoDAO()
                lista_clientes = dao.buscar_por_termo(termo)
                for c in lista_clientes:
                    vpn_formatado = 'Sim' if c.vpn else 'Não'
                    nome_cliente = c.cliente if c.cliente else "Sem Nome"
                    cnpj_cpf = c.cnpj_cpf if c.cnpj_cpf else "N/A"
                    qnt_servs = c.qnt_de_servs if c.qnt_de_servs is not None else 0
                    ad = c.ad if c.ad else "N/A"
                    ambiente = c.ambiente if c.ambiente else "N/A"
                    self.tabela_dedicado.insert("", "end", values=(
                        c.id, nome_cliente, cnpj_cpf, qnt_servs, ad, ambiente, vpn_formatado
                    ))
            except Exception as e:
                messagebox.showerror("Erro", f"Erro na pesquisa:\n{e}")

    def novo_dedicado(self):
        from views.form_cliente_view import FormClienteView
        FormClienteView(self.root, tabela_atualizacao=self.carregar_tabela_dedicados)
        
    def editar_dedicado(self):
        selecionado = self.tabela_dedicado.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um cliente na tabela para editar.")
            return
        item = self.tabela_dedicado.item(selecionado)
        id_cliente = item['values'][0]
        
        from views.form_cliente_view import FormClienteView
        FormClienteView(self.root, tabela_atualizacao=self.carregar_tabela_dedicados, cliente_id=id_cliente)

    def detalhar_dedicado(self):
        selecionado = self.tabela_dedicado.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um cliente na tabela para detalhar.")
            return
        item = self.tabela_dedicado.item(selecionado)
        id_cliente = item['values'][0]
        
        
        from views.form_cliente_view import FormClienteView
        FormClienteView(self.root, tabela_atualizacao=None, cliente_id=id_cliente, somente_leitura=True)

    def deletar_dedicado(self):
        selecionado = self.tabela_dedicado.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um cliente na tabela para deletar.")
            return
                     
        item = self.tabela_dedicado.item(selecionado)
        id_cliente = item['values'][0]
        nome_cliente = item['values'][1]
                 
        if messagebox.askyesno("Confirmar Exclusão", f"Tem a certeza que deseja excluir o cliente '{nome_cliente}'?\n\nIsto apagará permanentemente todos os servidores e bancos de dados associados a ele."):
            from dao.cliente_dedicado_dao import ClienteDedicadoDAO
            try:
                dao = ClienteDedicadoDAO()
                dao.deletar(id_cliente)
                messagebox.showinfo("Sucesso", f"O cliente '{nome_cliente}' foi deletado do sistema.")
                self.carregar_tabela_dedicados()
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível excluir o cliente. Detalhes:\n{e}")

    # ==========================================================
    # MÓDULO: CLIENTES COMPARTILHADOS
    # ==========================================================
    def abrir_compartilhados(self):
        self.limpar_area_central()

        ttk.Label(self.area_central, text='Módulo: Clientes Compartilhados',
                  style='Titulo.TLabel').grid(row=0, column=0, sticky='nw', pady=(0, 15))

        frame_ferramentas = tk.Frame(self.area_central, bg=self.branco_gelo)
        frame_ferramentas.grid(row=1, column=0, sticky='ew', pady=(0, 10))

        self.var_pesquisa_compartilhado = tk.StringVar()
        ent_pesquisa_compartilhado = ttk.Entry(
            frame_ferramentas,
            textvariable=self.var_pesquisa_compartilhado,
            width=50,
            font=("Segoe UI", 11)
        )
        ent_pesquisa_compartilhado.grid(row=0, column=0, padx=(0, 10))

        texto_dica_compartilhado = 'Pesquise por Razão Social, CNPJ/CPF...'
        ent_pesquisa_compartilhado.insert(0, texto_dica_compartilhado)
        ent_pesquisa_compartilhado.config(foreground='gray')

        def on_focus_in_comp(event):
            if ent_pesquisa_compartilhado.get() == texto_dica_compartilhado:
                ent_pesquisa_compartilhado.delete(0, 'end')
                ent_pesquisa_compartilhado.config(foreground='black')

        def on_focus_out_comp(event):
            if ent_pesquisa_compartilhado.get() == '':
                ent_pesquisa_compartilhado.insert(0, texto_dica_compartilhado)
                ent_pesquisa_compartilhado.config(foreground='gray')

        ent_pesquisa_compartilhado.bind('<FocusIn>', on_focus_in_comp)
        ent_pesquisa_compartilhado.bind('<FocusOut>', on_focus_out_comp)
        ent_pesquisa_compartilhado.bind('<KeyRelease>', lambda e: self.buscar_compartilhados())

        btn_buscar_comp = ttk.Button(frame_ferramentas, text="🔍 Buscar", command=self.buscar_compartilhados)
        btn_buscar_comp.grid(row=0, column=1, padx=(0, 20))

        btn_novo_comp = ttk.Button(frame_ferramentas, text="+ Cadastrar Novo", command=self.novo_compartilhado)
        btn_novo_comp.grid(row=0, column=2, padx=5)

        btn_detalhes_comp = ttk.Button(frame_ferramentas, text="Detalhar Cliente", command=self.detalhar_compartilhado)
        btn_detalhes_comp.grid(row=0, column=3, padx=5)

        btn_editar_comp = ttk.Button(frame_ferramentas, text="Editar Dados", command=self.editar_compartilhado)
        btn_editar_comp.grid(row=0, column=4, padx=5)

        btn_excluir_comp = tk.Button(frame_ferramentas, text="Deletar", bg="#dc3545", fg="white", relief="flat", command=self.deletar_compartilhado)
        btn_excluir_comp.grid(row=0, column=5, padx=5, ipady=3, ipadx=5)

        colunas_compartilhado = ('ID', 'Razão Social', 'CNPJ/CPF', 'Mercado', 'Tipo de Nuvem', 'POD', 'Status')
        self.tabela_compartilhado = ttk.Treeview(self.area_central, columns=colunas_compartilhado, show='headings', selectmode='browse')
        self.tabela_compartilhado.grid(row=2, column=0, sticky='nsew')

        larguras_colunas_compartilhado = [50, 300, 150, 100, 120, 60, 100]
        for i, col in enumerate(colunas_compartilhado):
            self.tabela_compartilhado.heading(col, text=col)
            self.tabela_compartilhado.column(col, width=larguras_colunas_compartilhado[i], anchor='center')

        scrollbar_compartilhado = ttk.Scrollbar(self.area_central, orient='vertical', command=self.tabela_compartilhado.yview)
        self.tabela_compartilhado.configure(yscrollcommand=scrollbar_compartilhado.set)
        scrollbar_compartilhado.grid(row=2, column=1, sticky='ns')

        self.area_central.rowconfigure(0, weight=0)
        self.area_central.rowconfigure(1, weight=0)
        self.area_central.rowconfigure(2, weight=1)

        self.carregar_tabela_compartilhados()

    def carregar_tabela_compartilhados(self):
        for item in self.tabela_compartilhado.get_children():
            self.tabela_compartilhado.delete(item)

        from dao.cliente_compartilhado_dao import ClienteCompartilhadoDAO

        try:
            dao = ClienteCompartilhadoDAO()
            lista_clientes = dao.listar_todos()
            for clientes in lista_clientes:
                self.tabela_compartilhado.insert('', 'end', values=(
                    clientes.id, clientes.razao_social, clientes.cpf_cnpj,
                    clientes.mercado, clientes.tipo_nuvem, clientes.pod, clientes.status
                ))
        except Exception as e:
            from util.logger import LoggerAuditoria
            LoggerAuditoria.erro(f'Erro ao carregar tabela de clientes compartilhados: {e}')
            messagebox.showerror('Erro', 'Não foi possível carregar os dados de clientes compartilhados na tabela.')

    def buscar_compartilhados(self):
        termo = self.var_pesquisa_compartilhado.get().strip()
        texto_dica = 'Pesquise por Razão Social, CNPJ/CPF...'

        if termo == texto_dica or termo == '':
            self.carregar_tabela_compartilhados()
        else:
            for item in self.tabela_compartilhado.get_children():
                self.tabela_compartilhado.delete(item)

            from dao.cliente_compartilhado_dao import ClienteCompartilhadoDAO
            try:
                dao = ClienteCompartilhadoDAO()
                lista_clientes = dao.buscar_por_termo(termo)
                for c in lista_clientes:
                    self.tabela_compartilhado.insert("", "end", values=(
                        c.id, c.razao_social, c.cpf_cnpj, c.mercado, c.tipo_nuvem, c.pod, c.status
                    ))
            except Exception as e:
                messagebox.showerror('Erro', f'Erro na pesquisa:\n{e}')

    def novo_compartilhado(self):
        from views.form_compartilhado_view import FormCompartilhadoView
        FormCompartilhadoView(self.root, tabela_atualizacao=self.carregar_tabela_compartilhados)

    def detalhar_compartilhado(self):
        selecionado = self.tabela_compartilhado.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um cliente na tabela para detalhar.")
            return
        item = self.tabela_compartilhado.item(selecionado)
        id_cliente = item['values'][0]

        from views.form_compartilhado_view import FormCompartilhadoView
        FormCompartilhadoView(self.root, tabela_atualizacao=None, cliente_id=id_cliente, somente_leitura=True)

    def editar_compartilhado(self):
        selecionado = self.tabela_compartilhado.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um cliente na tabela para editar.")
            return
        item = self.tabela_compartilhado.item(selecionado)
        id_cliente = item['values'][0]

        from views.form_compartilhado_view import FormCompartilhadoView
        FormCompartilhadoView(self.root, tabela_atualizacao=self.carregar_tabela_compartilhados, cliente_id=id_cliente)

    def deletar_compartilhado(self):
        selecionado = self.tabela_compartilhado.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um cliente na tabela para deletar.")
            return

        item = self.tabela_compartilhado.item(selecionado)
        id_cliente = item['values'][0]
        nome_cliente = item['values'][1]

        if messagebox.askyesno("Confirmar Exclusão", f"Tem a certeza que deseja excluir o cliente '{nome_cliente}'?\n\nIsto apagará permanentemente todos os bancos, usuários e integrações associadas a ele."):
            from dao.cliente_compartilhado_dao import ClienteCompartilhadoDAO
            try:
                dao = ClienteCompartilhadoDAO()
                dao.deletar(id_cliente)
                messagebox.showinfo("Sucesso", f"O cliente '{nome_cliente}' foi deletado do sistema.")
                self.carregar_tabela_compartilhados()
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível excluir o cliente. Detalhes:\n{e}")