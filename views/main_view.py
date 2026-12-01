import tkinter as tk
from tkinter import ttk, messagebox
from util.logger import LoggerAuditoria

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
        
        from util.estilo_tabela import ativar_zebrado_global
        ativar_zebrado_global(self.estilos)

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

    # ==========================================================
    # MÓDULO: DASHBOARD DE INTELIGÊNCIA (BI)
    # ==========================================================
    def abrir_dashboard(self):
        self.limpar_area_central()

        self.area_central.rowconfigure(0, weight=0)
        self.area_central.rowconfigure(1, weight=0)
        self.area_central.rowconfigure(2, weight=1)
        self.area_central.columnconfigure(0, weight=1)

        # Cabeçalho + Botão Atualizar
        frame_header = tk.Frame(self.area_central, bg=self.branco_gelo)
        frame_header.grid(row=0, column=0, sticky='ew', pady=(0, 18))
        frame_header.columnconfigure(0, weight=1)

        ttk.Label(
            frame_header,
            text='Dashboard de Inteligência (BI)',
            style='Titulo.TLabel'
        ).grid(row=0, column=0, sticky='w')

        tk.Button(
            frame_header,
            text='🔄 Atualizar Indicadores',
            font=('Segoe UI', 10, 'bold'),
            bg='#0d6efd',
            fg='white',
            bd=0,
            cursor='hand2',
            command=self.abrir_dashboard
        ).grid(row=0, column=1, sticky='e', ipadx=12, ipady=5)

        from dao.dashboard_dao import DashboardDAO
        resumo = DashboardDAO().obter_resumo_geral()

        # --- LINHA 1: 6 CARDS DE KPI (4 Gerais + 2 Clicáveis do Dia) ---
        frame_cards = tk.Frame(self.area_central, bg=self.branco_gelo)
        frame_cards.grid(row=1, column=0, sticky='ew', pady=(0, 20))
        for c in range(6):
            frame_cards.columnconfigure(c, weight=1, uniform='kpi')

        self._criar_card_kpi(
            frame_cards, col=0, total_cols=6,
            titulo='NUVEM DEDICADA',
            valor=str(resumo['dedicados_clientes']),
            subtitulo=f"Servidores: {resumo['dedicados_servidores']}",
            cor_borda='#0d6efd'
        )
        self._criar_card_kpi(
            frame_cards, col=1, total_cols=6,
            titulo='COMPARTILHADA (ATIVOS)',
            valor=str(resumo['comp_ativos']),
            subtitulo=f"Total: {resumo['comp_total']} | Usuários: {resumo['comp_usuarios']}",
            cor_borda='#198754'
        )
        self._criar_card_kpi(
            frame_cards, col=2, total_cols=6,
            titulo='GESTÃO FORTESRH',
            valor=str(resumo['rh_total']),
            subtitulo=f"Ded: {resumo['rh_dedicado']} | Comp: {resumo['rh_compartilhado']}",
            cor_borda='#6f42c1'
        )
        self._criar_card_kpi(
            frame_cards, col=3, total_cols=6,
            titulo='CANCELADOS (GERAL)',
            valor=str(resumo['canc_total']),
            subtitulo=f"Seg: {resumo['canc_seguranca']} | Total: {resumo['canc_desativado_total']}",
            cor_borda='#dc3545'
        )
        # Cards interativos do dia (clicáveis)
        self._criar_card_kpi(
            frame_cards, col=4, total_cols=6,
            titulo='CADASTRADOS HOJE ↗',
            valor=str(resumo['cadastros_hoje']),
            subtitulo=f"{resumo['cadastros_hoje_detalhe']} (Clique p/ ver)",
            cor_borda='#0dcaf0',
            comando_clique=self.abrir_modal_cadastros_hoje
        )
        self._criar_card_kpi(
            frame_cards, col=5, total_cols=6,
            titulo='CANCELAMENTOS HOJE ↗',
            valor=str(resumo['cancelamentos_hoje']),
            subtitulo='Clique para listar e detalhar',
            cor_borda='#fd7e14',
            comando_clique=self.abrir_modal_cancelamentos_hoje
        )

        # --- LINHA 2: DISTRIBUIÇÕES + ÚLTIMOS CANCELAMENTOS ---
        frame_inferior = tk.Frame(self.area_central, bg=self.branco_gelo)
        frame_inferior.grid(row=2, column=0, sticky='nsew')
        frame_inferior.columnconfigure(0, weight=2)
        frame_inferior.columnconfigure(1, weight=3)
        frame_inferior.rowconfigure(0, weight=1)

        # Coluna Esquerda: Barras de Distribuição
        card_dist = tk.Frame(frame_inferior, bg='#ffffff', bd=1, relief='solid', padx=18, pady=15)
        card_dist.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        card_dist.columnconfigure(0, weight=1)

        tk.Label(
            card_dist,
            text='Distribuição por Mercado (Compartilhada)',
            font=('Segoe UI', 11, 'bold'),
            bg='#ffffff',
            fg='#212529'
        ).pack(anchor='w', pady=(0, 8))

        self._desenhar_barras(card_dist, resumo['mercados'], '#0d6efd')

        tk.Frame(card_dist, bg='#dee2e6', height=1).pack(fill='x', pady=14)

        tk.Label(
            card_dist,
            text='Bancos Hospedados por SGBD (Compartilhada)',
            font=('Segoe UI', 11, 'bold'),
            bg='#ffffff',
            fg='#212529'
        ).pack(anchor='w', pady=(0, 8))

        self._desenhar_barras(card_dist, resumo['bancos_comp'], '#198754')

        # Coluna Direita: Tabela de Últimos Cancelamentos
        card_recentes = tk.Frame(frame_inferior, bg='#ffffff', bd=1, relief='solid', padx=18, pady=15)
        card_recentes.grid(row=0, column=1, sticky='nsew', padx=(10, 0))
        card_recentes.rowconfigure(1, weight=1)
        card_recentes.columnconfigure(0, weight=1)

        topo_rec = tk.Frame(card_recentes, bg='#ffffff')
        topo_rec.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, 10))
        topo_rec.columnconfigure(0, weight=1)

        tk.Label(
            topo_rec,
            text='Últimos Cancelamentos Registrados (duplo clique p/ detalhar)',
            font=('Segoe UI', 11, 'bold'),
            bg='#ffffff',
            fg='#212529'
        ).grid(row=0, column=0, sticky='w')

        cols_rec = ('ID', 'Cliente', 'Nuvem', 'Fase', 'Início', 'Chamado', 'Técnico')
        larg_rec = [45, 200, 90, 125, 85, 85, 105]

        tab_rec = ttk.Treeview(card_recentes, columns=cols_rec, show='headings', selectmode='browse')
        tab_rec.grid(row=1, column=0, sticky='nsew')

        for i, col in enumerate(cols_rec):
            tab_rec.heading(col, text=col)
            tab_rec.column(col, width=larg_rec[i], anchor='center')

        sb_rec = ttk.Scrollbar(card_recentes, orient='vertical', command=tab_rec.yview)
        tab_rec.configure(yscrollcommand=sb_rec.set)
        sb_rec.grid(row=1, column=1, sticky='ns')

        for item in resumo['ultimos_cancelamentos']:
            tab_rec.insert('', 'end', values=(
                item[0], item[1] or '', item[2] or '', item[3] or '',
                item[4] or '', item[5] or '', item[6] or ''
            ))

        def detalhar_recente(event=None):
            sel = tab_rec.selection()
            if not sel:
                messagebox.showwarning('Aviso', 'Selecione um cancelamento na tabela para detalhar.')
                return
            id_canc = tab_rec.item(sel)['values'][0]
            from views.form_cancelado_view import FormCanceladoView
            FormCanceladoView(
                self.root,
                registro_id=id_canc,
                somente_leitura=True,
                usuario_logado=self.usuario.username
            )

        tab_rec.bind('<Double-1>', detalhar_recente)
        tk.Button(
            topo_rec,
            text='🔍 Detalhar',
            font=('Segoe UI', 9, 'bold'),
            bg='#6c757d',
            fg='white',
            bd=0,
            cursor='hand2',
            command=detalhar_recente
        ).grid(row=0, column=1, sticky='e', ipadx=10, ipady=3)

    def _criar_card_kpi(self, pai, col, total_cols, titulo, valor, subtitulo, cor_borda, comando_clique=None):
        espacamento = (0, 8) if col < (total_cols - 1) else (0, 0)
        cursor_tipo = 'hand2' if comando_clique else ''
        cor_fundo = '#f8fbff' if comando_clique else '#ffffff'

        card_externo = tk.Frame(pai, bg=cor_fundo, bd=1, relief='solid', cursor=cursor_tipo)
        card_externo.grid(row=0, column=col, sticky='nsew', padx=espacamento)

        faixa = tk.Frame(card_externo, bg=cor_borda, width=6, cursor=cursor_tipo)
        faixa.pack(side='left', fill='y')

        corpo = tk.Frame(card_externo, bg=cor_fundo, padx=12, pady=12, cursor=cursor_tipo)
        corpo.pack(side='left', fill='both', expand=True)

        lbl_tit = tk.Label(
            corpo, text=titulo, font=('Segoe UI', 8, 'bold'),
            bg=cor_fundo, fg='#0d6efd' if comando_clique else '#6c757d', cursor=cursor_tipo
        )
        lbl_tit.pack(anchor='w')

        lbl_val = tk.Label(
            corpo, text=valor, font=('Segoe UI', 22, 'bold'),
            bg=cor_fundo, fg='#212529', cursor=cursor_tipo
        )
        lbl_val.pack(anchor='w', pady=(2, 2))

        lbl_sub = tk.Label(
            corpo, text=subtitulo, font=('Segoe UI', 8),
            bg=cor_fundo, fg='#495057', cursor=cursor_tipo
        )
        lbl_sub.pack(anchor='w')

        if comando_clique:
            for w in (card_externo, faixa, corpo, lbl_tit, lbl_val, lbl_sub):
                w.bind('<Button-1>', lambda e: comando_clique())

    def _desenhar_barras(self, pai, lista_tuplas, cor_barra):
        if not lista_tuplas:
            tk.Label(pai, text='Sem dados registrados.', font=('Segoe UI', 9), bg='#ffffff', fg='#6c757d').pack(anchor='w')
            return

        total = sum(qtd for _, qtd in lista_tuplas) or 1
        for nome, qtd in lista_tuplas[:5]:
            perc = int((qtd / total) * 100)
            linha = tk.Frame(pai, bg='#ffffff')
            linha.pack(fill='x', pady=4)

            topo = tk.Frame(linha, bg='#ffffff')
            topo.pack(fill='x')
            tk.Label(topo, text=str(nome), font=('Segoe UI', 9, 'bold'), bg='#ffffff', fg='#495057').pack(side='left')
            tk.Label(topo, text=f'{qtd} ({perc}%)', font=('Segoe UI', 9), bg='#ffffff', fg='#6c757d').pack(side='right')

            fundo_barra = tk.Frame(linha, bg='#e9ecef', height=8)
            fundo_barra.pack(fill='x', pady=(2, 0))
            fundo_barra.update_idletasks()
            preenchimento = tk.Frame(fundo_barra, bg=cor_barra, height=8)
            preenchimento.place(relx=0, rely=0, relwidth=max(perc / 100, 0.02), relheight=1.0)

    # ==========================================================
    # MODAIS INTERATIVOS DO DASHBOARD (DRILL-DOWN DO DIA)
    # ==========================================================
    def abrir_modal_cadastros_hoje(self):
        from dao.dashboard_dao import DashboardDAO
        registros = DashboardDAO().listar_cadastros_hoje()

        janela = tk.Toplevel(self.root)
        janela.title('Clientes Cadastrados Hoje')
        janela.geometry('900x460')
        janela.configure(bg='#ffffff')
        janela.grab_set()
        janela.focus_force()

        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (900 // 2)
        y = (janela.winfo_screenheight() // 2) - (460 // 2)
        janela.geometry(f'+{x}+{y}')

        topo = tk.Frame(janela, bg='#ffffff')
        topo.pack(fill='x', padx=20, pady=(15, 10))

        tk.Label(
            topo,
            text=f'Clientes Cadastrados Hoje ({len(registros)})',
            font=('Segoe UI', 14, 'bold'),
            bg='#ffffff',
            fg='#212529'
        ).pack(side='left')

        tk.Label(
            topo,
            text='Dica: selecione um cliente e clique em Detalhar (ou dê duplo clique).',
            font=('Segoe UI', 9),
            bg='#ffffff',
            fg='#6c757d'
        ).pack(side='right')

        frame_tab = tk.Frame(janela, bg='#ffffff')
        frame_tab.pack(fill='both', expand=True, padx=20, pady=5)
        frame_tab.rowconfigure(0, weight=1)
        frame_tab.columnconfigure(0, weight=1)

        colunas = ('Idx', 'ID', 'Módulo', 'Cliente / Razão Social', 'CNPJ / CPF', 'Hora', 'Cadastrado Por')
        larguras = [0, 55, 175, 290, 145, 70, 125]

        tree = ttk.Treeview(
            frame_tab,
            columns=colunas,
            displaycolumns=('ID', 'Módulo', 'Cliente / Razão Social', 'CNPJ / CPF', 'Hora', 'Cadastrado Por'),
            show='headings',
            selectmode='browse'
        )
        tree.grid(row=0, column=0, sticky='nsew')

        for i, col in enumerate(colunas):
            tree.heading(col, text=col)
            tree.column(col, width=larguras[i], anchor='center')

        sb = ttk.Scrollbar(frame_tab, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        sb.grid(row=0, column=1, sticky='ns')

        for idx, r in enumerate(registros):
            tree.insert('', 'end', values=(
                idx, r['id'], r['modulo'], r['nome'], r['documento'], r['hora'], r['responsavel']
            ))

        def detalhar_selecionado(event=None):
            sel = tree.selection()
            if not sel:
                messagebox.showwarning('Aviso', 'Selecione um registro na tabela para detalhar.', parent=janela)
                return

            idx_escolhido = int(tree.item(sel)['values'][0])
            item = registros[idx_escolhido]
            chave = item['chave_modulo']
            reg_id = item['id']

            if chave == 'dedicado':
                from views.form_cliente_view import FormClienteView
                FormClienteView(self.root, cliente_id=reg_id, somente_leitura=True)
            elif chave == 'compartilhado':
                from views.form_compartilhado_view import FormCompartilhadoView
                FormCompartilhadoView(self.root, cliente_id=reg_id, somente_leitura=True)
            elif chave == 'fortesrh':
                from views.form_fortesrh_view import FormFortesRHView
                FormFortesRHView(
                    self.root,
                    tipo_ambiente=item['ambiente'],
                    registro_id=reg_id,
                    somente_leitura=True,
                    usuario_logado=self.usuario.username
                )

        tree.bind('<Double-1>', detalhar_selecionado)

        rodape = tk.Frame(janela, bg='#ffffff')
        rodape.pack(fill='x', padx=20, pady=15)

        tk.Button(
            rodape,
            text='Fechar',
            font=('Segoe UI', 10, 'bold'),
            bg='#ffffff',
            fg='#dc3545',
            bd=1,
            relief='solid',
            cursor='hand2',
            command=janela.destroy
        ).pack(side='right', padx=(10, 0), ipadx=15, ipady=4)

        tk.Button(
            rodape,
            text='🔍 Detalhar Cliente Selecionado',
            font=('Segoe UI', 10, 'bold'),
            bg='#0d6efd',
            fg='white',
            bd=0,
            cursor='hand2',
            command=detalhar_selecionado
        ).pack(side='right', ipadx=15, ipady=5)

    def abrir_modal_cancelamentos_hoje(self):
        from dao.dashboard_dao import DashboardDAO
        registros = DashboardDAO().listar_cancelamentos_hoje()

        janela = tk.Toplevel(self.root)
        janela.title('Cancelamentos Registrados Hoje')
        janela.geometry('920x460')
        janela.configure(bg='#ffffff')
        janela.grab_set()
        janela.focus_force()

        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (920 // 2)
        y = (janela.winfo_screenheight() // 2) - (460 // 2)
        janela.geometry(f'+{x}+{y}')

        topo = tk.Frame(janela, bg='#ffffff')
        topo.pack(fill='x', padx=20, pady=(15, 10))

        tk.Label(
            topo,
            text=f'Cancelamentos Registrados Hoje ({len(registros)})',
            font=('Segoe UI', 14, 'bold'),
            bg='#ffffff',
            fg='#212529'
        ).pack(side='left')

        tk.Label(
            topo,
            text='Dica: selecione um cancelamento e clique em Detalhar (ou dê duplo clique).',
            font=('Segoe UI', 9),
            bg='#ffffff',
            fg='#6c757d'
        ).pack(side='right')

        frame_tab = tk.Frame(janela, bg='#ffffff')
        frame_tab.pack(fill='both', expand=True, padx=20, pady=5)
        frame_tab.rowconfigure(0, weight=1)
        frame_tab.columnconfigure(0, weight=1)

        colunas = ('ID', 'Razão Social', 'CNPJ / CPF', 'Tipo Nuvem', 'Status Cancelamento', 'Chamado', 'Técnico', 'Hora')
        larguras = [50, 240, 135, 100, 140, 95, 110, 65]

        tree = ttk.Treeview(frame_tab, columns=colunas, show='headings', selectmode='browse')
        tree.grid(row=0, column=0, sticky='nsew')

        for i, col in enumerate(colunas):
            tree.heading(col, text=col)
            tree.column(col, width=larguras[i], anchor='center')

        sb = ttk.Scrollbar(frame_tab, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        sb.grid(row=0, column=1, sticky='ns')

        for r in registros:
            tree.insert('', 'end', values=(
                r['id'], r['cliente_razao'], r['cnpj_cpf'], r['tipo_nuvem'],
                r['status_cancelamento'], r['chamado'], r['tecnico'], r['hora']
            ))

        def detalhar_selecionado(event=None):
            sel = tree.selection()
            if not sel:
                messagebox.showwarning('Aviso', 'Selecione um cancelamento na tabela para detalhar.', parent=janela)
                return

            reg_id = tree.item(sel)['values'][0]
            from views.form_cancelado_view import FormCanceladoView
            FormCanceladoView(
                self.root,
                registro_id=reg_id,
                somente_leitura=True,
                usuario_logado=self.usuario.username
            )

        tree.bind('<Double-1>', detalhar_selecionado)

        rodape = tk.Frame(janela, bg='#ffffff')
        rodape.pack(fill='x', padx=20, pady=15)

        tk.Button(
            rodape,
            text='Fechar',
            font=('Segoe UI', 10, 'bold'),
            bg='#ffffff',
            fg='#dc3545',
            bd=1,
            relief='solid',
            cursor='hand2',
            command=janela.destroy
        ).pack(side='right', padx=(10, 0), ipadx=15, ipady=4)

        tk.Button(
            rodape,
            text='🔍 Detalhar Cancelamento',
            font=('Segoe UI', 10, 'bold'),
            bg='#fd7e14',
            fg='white',
            bd=0,
            cursor='hand2',
            command=detalhar_selecionado
        ).pack(side='right', ipadx=15, ipady=5)
        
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
                LoggerAuditoria.registrar(self.usuario.username, "EXCLUSAO_FORTESRH", f"Excluiu FortesRH '{nome}' (ID #{id_reg})")
            except Exception as e:
                messagebox.showerror('Erro', f'Erro ao excluir registro:\n{e}')



    # ==========================================================
    # MÓDULO: CLIENTES CANCELADOS
    # ==========================================================
    def abrir_cancelamentos(self):
        self.limpar_area_central()

        ttk.Label(
            self.area_central,
            text='Módulo: Clientes Cancelados',
            style='Titulo.TLabel'
        ).grid(row=0, column=0, sticky='nw', pady=(0, 15))

        frame_ferramentas = tk.Frame(self.area_central, bg='#f8f9fa')
        frame_ferramentas.grid(row=1, column=0, sticky='ew', pady=(0, 10))

        self.var_pesquisa_canc = tk.StringVar()
        ent_pesquisa_canc = ttk.Entry(
            frame_ferramentas,
            textvariable=self.var_pesquisa_canc,
            width=42,
            font=('Segoe UI', 11)
        )
        ent_pesquisa_canc.grid(row=0, column=0, padx=(0, 10))

        texto_dica_canc = 'Pesquise por Razão Social, CNPJ/CPF, Chamado ou Técnico...'
        ent_pesquisa_canc.insert(0, texto_dica_canc)
        ent_pesquisa_canc.config(foreground='gray')

        def on_focus_in_canc(event):
            if ent_pesquisa_canc.get() == texto_dica_canc:
                ent_pesquisa_canc.delete(0, 'end')
                ent_pesquisa_canc.config(foreground='black')

        def on_focus_out_canc(event):
            if ent_pesquisa_canc.get() == '':
                ent_pesquisa_canc.insert(0, texto_dica_canc)
                ent_pesquisa_canc.config(foreground='gray')

        ent_pesquisa_canc.bind('<FocusIn>', on_focus_in_canc)
        ent_pesquisa_canc.bind('<FocusOut>', on_focus_out_canc)
        ent_pesquisa_canc.bind('<KeyRelease>', lambda e: self.buscar_cancelados())

        ttk.Button(frame_ferramentas, text='🔍 Buscar', command=self.buscar_cancelados).grid(row=0, column=1, padx=(0, 15))
        ttk.Button(frame_ferramentas, text='+ Registrar Cancelamento', command=self.novo_cancelado).grid(row=0, column=2, padx=5)
        ttk.Button(frame_ferramentas, text='Detalhar', command=self.detalhar_cancelado).grid(row=0, column=3, padx=5)
        ttk.Button(frame_ferramentas, text='Editar Dados', command=self.editar_cancelado).grid(row=0, column=4, padx=5)
        tk.Button(
            frame_ferramentas,
            text='Deletar',
            bg='#dc3545',
            fg='white',
            relief='flat',
            command=self.deletar_cancelado
        ).grid(row=0, column=5, padx=5, ipady=3, ipadx=5)

        frame_tabela_canc = tk.Frame(self.area_central, bg='#f8f9fa')
        frame_tabela_canc.grid(row=2, column=0, sticky='nsew')
        frame_tabela_canc.rowconfigure(0, weight=1)
        frame_tabela_canc.columnconfigure(0, weight=1)

        colunas = (
            'ID', 'Status', 'Status Cancelamento', 'Tipo Nuvem', 'POD',
            'Razão Social', 'CNPJ/CPF', 'Início', 'Final', 'Chamado', 'Técnico'
        )
        larguras = [50, 150, 150, 110, 60, 260, 140, 95, 95, 110, 160]

        self.tabela_canc = ttk.Treeview(frame_tabela_canc, columns=colunas, show='headings', selectmode='browse')
        self.tabela_canc.grid(row=0, column=0, sticky='nsew')

        for i, col in enumerate(colunas):
            self.tabela_canc.heading(col, text=col)
            self.tabela_canc.column(
                col,
                width=larguras[i],
                minwidth=larguras[i],
                stretch=False,
                anchor='center'
            )

        sb_v = ttk.Scrollbar(frame_tabela_canc, orient='vertical', command=self.tabela_canc.yview)
        self.tabela_canc.configure(yscrollcommand=sb_v.set)
        sb_v.grid(row=0, column=1, sticky='ns')

        sb_h = ttk.Scrollbar(frame_tabela_canc, orient='horizontal', command=self.tabela_canc.xview)
        self.tabela_canc.configure(xscrollcommand=sb_h.set)
        sb_h.grid(row=1, column=0, sticky='we')

        self.area_central.rowconfigure(0, weight=0)
        self.area_central.rowconfigure(1, weight=0)
        self.area_central.rowconfigure(2, weight=1)

        self.carregar_tabela_cancelados()

    def _inserir_linhas_cancelados(self, lista_registros):
        for r in lista_registros:
            self.tabela_canc.insert('', 'end', values=(
                r.id, r.status, r.status_cancelamento, r.tipo_nuvem, r.pod,
                r.cliente_razao, r.cnpj_cpf, r.inicio_cancelamento,
                r.final_cancelamento, r.chamado, r.tecnico_responsavel
            ))

    def carregar_tabela_cancelados(self):
        for item in self.tabela_canc.get_children():
            self.tabela_canc.delete(item)

        from dao.cliente_cancelado_dao import ClienteCanceladoDAO
        try:
            dao = ClienteCanceladoDAO()
            lista = dao.listar_todos()
            self._inserir_linhas_cancelados(lista)
        except Exception as e:
            from util.logger import LoggerAuditoria
            LoggerAuditoria.erro(f'Erro ao carregar tabela de cancelados: {e}')
            messagebox.showerror('Erro', 'Não foi possível carregar os clientes cancelados.')

    def buscar_cancelados(self):
        termo = self.var_pesquisa_canc.get().strip()
        texto_dica = 'Pesquise por Razão Social, CNPJ/CPF, Chamado ou Técnico...'

        if termo == texto_dica or termo == '':
            self.carregar_tabela_cancelados()
        else:
            for item in self.tabela_canc.get_children():
                self.tabela_canc.delete(item)

            from dao.cliente_cancelado_dao import ClienteCanceladoDAO
            try:
                dao = ClienteCanceladoDAO()
                lista = dao.buscar_por_termo(termo)
                self._inserir_linhas_cancelados(lista)
            except Exception as e:
                messagebox.showerror('Erro', f'Erro na pesquisa de cancelados:\n{e}')

    def novo_cancelado(self):
        from views.form_cancelado_view import FormCanceladoView
        FormCanceladoView(
            self.root,
            tabela_atualizacao=self.carregar_tabela_cancelados,
            usuario_logado=self.usuario.username
        )

    def detalhar_cancelado(self):
        selecionado = self.tabela_canc.selection()
        if not selecionado:
            messagebox.showwarning('Aviso', 'Selecione um registro na tabela para detalhar.')
            return
        id_reg = self.tabela_canc.item(selecionado)['values'][0]

        from views.form_cancelado_view import FormCanceladoView
        FormCanceladoView(
            self.root,
            tabela_atualizacao=None,
            registro_id=id_reg,
            somente_leitura=True,
            usuario_logado=self.usuario.username
        )

    def editar_cancelado(self):
        selecionado = self.tabela_canc.selection()
        if not selecionado:
            messagebox.showwarning('Aviso', 'Selecione um registro na tabela para editar.')
            return
        id_reg = self.tabela_canc.item(selecionado)['values'][0]

        from views.form_cancelado_view import FormCanceladoView
        FormCanceladoView(
            self.root,
            tabela_atualizacao=self.carregar_tabela_cancelados,
            registro_id=id_reg,
            usuario_logado=self.usuario.username
        )

    def deletar_cancelado(self):
        selecionado = self.tabela_canc.selection()
        if not selecionado:
            messagebox.showwarning('Aviso', 'Selecione um registro na tabela para deletar.')
            return

        valores = self.tabela_canc.item(selecionado)['values']
        id_reg = valores[0]
        nome = valores[5]

        if messagebox.askyesno('Confirmar Exclusão', f"Deseja realmente excluir o cancelamento de '{nome}'?"):
            from dao.cliente_cancelado_dao import ClienteCanceladoDAO
            try:
                dao = ClienteCanceladoDAO()
                dao.deletar(id_reg)
                messagebox.showinfo('Sucesso', 'Cancelamento excluído com sucesso.')
                LoggerAuditoria.registrar(self.usuario.username, "EXCLUSAO_CANCELAMENTO", f"Excluiu cancelamento de '{nome}' (ID #{id_reg})")
                self.carregar_tabela_cancelados()
            except Exception as e:
                messagebox.showerror('Erro', f'Erro ao excluir registro:\n{e}')
        
    # ==========================================================
    # MÓDULO: CONFIGURAÇÕES, UTILIZADORES E AUDITORIA
    # ==========================================================
    def abrir_configuracoes(self):
        self.limpar_area_central()

        self.area_central.rowconfigure(0, weight=0)
        self.area_central.rowconfigure(1, weight=1)
        self.area_central.columnconfigure(0, weight=1)

        ttk.Label(
            self.area_central,
            text='Configurações, Acessos e Auditoria',
            style='Titulo.TLabel'
        ).grid(row=0, column=0, sticky='nw', pady=(0, 15))

        notebook_cfg = ttk.Notebook(self.area_central)
        notebook_cfg.grid(row=1, column=0, sticky='nsew')

        aba_conta = tk.Frame(notebook_cfg, bg='#ffffff', padx=25, pady=20)
        notebook_cfg.add(aba_conta, text='  🔑 Minha Conta  ')
        self._construir_aba_minha_conta(aba_conta)

        eh_master = str(getattr(self.usuario, 'nivel_acesso', '')).upper() == 'MASTER'
        if eh_master:
            aba_usuarios = tk.Frame(notebook_cfg, bg='#ffffff', padx=20, pady=15)
            aba_auditoria = tk.Frame(notebook_cfg, bg='#ffffff', padx=20, pady=15)
            notebook_cfg.add(aba_usuarios, text='  👥 Gestão de Utilizadores  ')
            notebook_cfg.add(aba_auditoria, text='  🛡️ Logs de Auditoria  ')

            self._construir_aba_usuarios(aba_usuarios)
            self._construir_aba_auditoria(aba_auditoria)
            notebook_cfg.select(aba_auditoria)

    def _construir_aba_minha_conta(self, pai):
        tk.Label(
            pai,
            text=f'Utilizador Conectado: {self.usuario.username}  |  Perfil: {self.usuario.nivel_acesso}',
            font=('Segoe UI', 12, 'bold'),
            bg='#ffffff',
            fg='#212529'
        ).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 20))

        card = tk.LabelFrame(
            pai,
            text=' Alterar Minha Senha de Acesso ',
            font=('Segoe UI', 10, 'bold'),
            bg='#ffffff',
            fg='#495057',
            padx=20,
            pady=15
        )
        card.grid(row=1, column=0, sticky='nw')

        v_nova = tk.StringVar()
        v_conf = tk.StringVar()

        tk.Label(card, text='Nova Senha:', font=('Segoe UI', 9, 'bold'), bg='#ffffff').grid(row=0, column=0, sticky='w', pady=(0, 3))
        ttk.Entry(card, textvariable=v_nova, width=32, font=('Segoe UI', 10), show='*').grid(row=1, column=0, pady=(0, 12), ipady=3)

        tk.Label(card, text='Confirmar Nova Senha:', font=('Segoe UI', 9, 'bold'), bg='#ffffff').grid(row=2, column=0, sticky='w', pady=(0, 3))
        ttk.Entry(card, textvariable=v_conf, width=32, font=('Segoe UI', 10), show='*').grid(row=3, column=0, pady=(0, 15), ipady=3)

        def confirmar_troca():
            s1 = v_nova.get().strip()
            s2 = v_conf.get().strip()
            if len(s1) < 6:
                messagebox.showwarning('Aviso', 'A nova senha deve ter pelo menos 6 caracteres.')
                return
            if s1 != s2:
                messagebox.showwarning('Aviso', 'A confirmação de senha não confere.')
                return
            try:
                from dao.usuario_dao import UsuarioDAO
                UsuarioDAO().alterar_propria_senha(self.usuario.id, self.usuario.username, s1)
                v_nova.set('')
                v_conf.set('')
                messagebox.showinfo('Sucesso', 'Senha atualizada com criptografia segura!')
            except Exception as e:
                messagebox.showerror('Erro', f'Falha ao alterar senha:\n{e}')

        tk.Button(
            card, text='Atualizar Minha Senha ✔',
            font=('Segoe UI', 10, 'bold'), bg='#0d6efd', fg='white',
            bd=0, cursor='hand2', command=confirmar_troca
        ).grid(row=4, column=0, sticky='e', ipadx=14, ipady=5)

    def _construir_aba_usuarios(self, pai):
        pai.rowconfigure(1, weight=1)
        pai.columnconfigure(0, weight=1)

        barra = tk.Frame(pai, bg='#ffffff')
        barra.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, 10))

        ttk.Button(barra, text='+ Novo Utilizador', command=self.novo_usuario_sistema).pack(side='left', padx=(0, 8))
        ttk.Button(barra, text='Editar / Redefinir Senha', command=self.editar_usuario_sistema).pack(side='left', padx=5)
        tk.Button(
            barra, text='Excluir Utilizador', bg='#dc3545', fg='white', relief='flat',
            command=self.deletar_usuario_sistema
        ).pack(side='left', padx=5, ipadx=8, ipady=3)
        ttk.Button(barra, text='🔄 Recarregar', command=self.carregar_tabela_usuarios).pack(side='right')

        cols = ('ID', 'Utilizador / E-mail', 'Nível de Acesso', 'Status', 'Criado Em', 'Criptografia')
        larg = [60, 320, 140, 110, 160, 140]

        self.tabela_usuarios_sis = ttk.Treeview(pai, columns=cols, show='headings', selectmode='browse')
        self.tabela_usuarios_sis.grid(row=1, column=0, sticky='nsew')

        for i, col in enumerate(cols):
            self.tabela_usuarios_sis.heading(col, text=col)
            self.tabela_usuarios_sis.column(col, width=larg[i], anchor='center')

        sb = ttk.Scrollbar(pai, orient='vertical', command=self.tabela_usuarios_sis.yview)
        self.tabela_usuarios_sis.configure(yscrollcommand=sb.set)
        sb.grid(row=1, column=1, sticky='ns')

        self.carregar_tabela_usuarios()

    def carregar_tabela_usuarios(self):
        for item in self.tabela_usuarios_sis.get_children():
            self.tabela_usuarios_sis.delete(item)

        from dao.usuario_dao import UsuarioDAO
        for u in UsuarioDAO().listar_todos():
            tipo_hash = 'Bcrypt ✔' if str(u.senha).startswith('$') else 'Texto Puro ⚠'
            self.tabela_usuarios_sis.insert('', 'end', values=(
                u.id, u.username, u.nivel_acesso, u.status, u.data_criacao, tipo_hash
            ))

    def novo_usuario_sistema(self):
        from views.form_usuario_view import FormUsuarioView
        FormUsuarioView(
            self.root,
            tabela_atualizacao=self.carregar_tabela_usuarios,
            usuario_operador=self.usuario.username
        )

    def editar_usuario_sistema(self):
        sel = self.tabela_usuarios_sis.selection()
        if not sel:
            messagebox.showwarning('Aviso', 'Selecione um utilizador na tabela para editar.')
            return
        id_u = self.tabela_usuarios_sis.item(sel)['values'][0]
        from views.form_usuario_view import FormUsuarioView
        FormUsuarioView(
            self.root,
            tabela_atualizacao=self.carregar_tabela_usuarios,
            usuario_id=id_u,
            usuario_operador=self.usuario.username
        )

    def deletar_usuario_sistema(self):
        sel = self.tabela_usuarios_sis.selection()
        if not sel:
            messagebox.showwarning('Aviso', 'Selecione um utilizador na tabela para excluir.')
            return
        valores = self.tabela_usuarios_sis.item(sel)['values']
        id_u, login_alvo = valores[0], valores[1]

        if str(login_alvo).lower() == str(self.usuario.username).lower():
            messagebox.showwarning('Operação Bloqueada', 'Não é permitido excluir o próprio utilizador conectado.')
            return

        if messagebox.askyesno('Confirmar Exclusão', f"Deseja realmente excluir o utilizador '{login_alvo}'?"):
            from dao.usuario_dao import UsuarioDAO
            try:
                UsuarioDAO().deletar(id_u, username_alvo=login_alvo, usuario_operador=self.usuario.username)
                self.carregar_tabela_usuarios()
                messagebox.showinfo('Sucesso', 'Utilizador removido com sucesso.')
            except Exception as e:
                messagebox.showerror('Erro', f'Falha ao excluir utilizador:\n{e}')

    def _construir_aba_auditoria(self, pai):
        pai.rowconfigure(1, weight=1)
        pai.columnconfigure(0, weight=1)

        barra = tk.Frame(pai, bg='#ffffff')
        barra.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, 10))

        tk.Label(barra, text='Pesquisar:', font=('Segoe UI', 9, 'bold'), bg='#ffffff').pack(side='left', padx=(0, 6))
        self.v_busca_audit = tk.StringVar()
        ent_busca = ttk.Entry(barra, textvariable=self.v_busca_audit, width=36, font=('Segoe UI', 10))
        ent_busca.pack(side='left', padx=(0, 12))
        ent_busca.bind('<KeyRelease>', lambda e: self.filtrar_tabela_auditoria())

        tk.Label(barra, text='Tipo de Ação:', font=('Segoe UI', 9, 'bold'), bg='#ffffff').pack(side='left', padx=(0, 6))
        self.v_acao_audit = tk.StringVar(value='TODAS')
        cb_acao = ttk.Combobox(
            barra,
            textvariable=self.v_acao_audit,
            values=['TODAS', 'LOGIN', 'CADASTRO', 'EDICAO', 'EXCLUSAO', 'CANCELAMENTO', 'USUARIO', 'SENHA'],
            state='readonly',
            width=16,
            font=('Segoe UI', 10)
        )
        cb_acao.pack(side='left', padx=(0, 10))
        cb_acao.bind('<<ComboboxSelected>>', lambda e: self.filtrar_tabela_auditoria())

        ttk.Button(barra, text='🔄 Atualizar Logs', command=self.filtrar_tabela_auditoria).pack(side='right')

        cols = ('ID', 'Data / Hora', 'Utilizador', 'Ação', 'Detalhes da Operação')
        larg = [60, 150, 210, 150, 520]

        self.tabela_auditoria = ttk.Treeview(pai, columns=cols, show='headings', selectmode='browse')
        self.tabela_auditoria.grid(row=1, column=0, sticky='nsew')

        for i, col in enumerate(cols):
            self.tabela_auditoria.heading(col, text=col)
            ancora = 'w' if col == 'Detalhes da Operação' else 'center'
            self.tabela_auditoria.column(col, width=larg[i], minwidth=larg[i], stretch=(col == 'Detalhes da Operação'), anchor=ancora)

        sb_v = ttk.Scrollbar(pai, orient='vertical', command=self.tabela_auditoria.yview)
        self.tabela_auditoria.configure(yscrollcommand=sb_v.set)
        sb_v.grid(row=1, column=1, sticky='ns')

        self.filtrar_tabela_auditoria()

    def filtrar_tabela_auditoria(self):
        for item in self.tabela_auditoria.get_children():
            self.tabela_auditoria.delete(item)

        from dao.auditoria_dao import AuditoriaDAO
        termo = self.v_busca_audit.get().strip()
        acao = self.v_acao_audit.get().strip()
        for linha in AuditoriaDAO().buscar_filtrados(termo=termo, acao_filtro=acao):
            self.tabela_auditoria.insert('', 'end', values=linha)

    def fazer_logoff(self):
        if messagebox.askyesno("Sair", "Deseja realmente encerrar a sessão?"):
            LoggerAuditoria.registrar(self.usuario.username, "LOGOFF", "Encerrou a sessão no sistema.")
            try:
                self.root.state('normal')
            except Exception:
                pass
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
        FormClienteView(
            self.root,
            tabela_atualizacao=self.carregar_tabela_dedicados,
            usuario_logado=self.usuario.username
        )

    def editar_dedicado(self):
        selecionado = self.tabela_dedicado.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um cliente na tabela para editar.")
            return
        item = self.tabela_dedicado.item(selecionado)
        id_cliente = item['values'][0]

        from views.form_cliente_view import FormClienteView
        FormClienteView(
            self.root,
            tabela_atualizacao=self.carregar_tabela_dedicados,
            cliente_id=id_cliente,
            usuario_logado=self.usuario.username
        )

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
                LoggerAuditoria.registrar(self.usuario.username, "EXCLUSAO_DEDICADO", f"Excluiu cliente dedicado ID #{id_cliente}")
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
        FormCompartilhadoView(
            self.root,
            tabela_atualizacao=self.carregar_tabela_compartilhados,
            usuario_logado=self.usuario.username
        )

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
        FormCompartilhadoView(
            self.root,
            tabela_atualizacao=self.carregar_tabela_compartilhados,
            cliente_id=id_cliente,
            usuario_logado=self.usuario.username
        )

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
                LoggerAuditoria.registrar(self.usuario.username, "EXCLUSAO_COMPARTILHADO", f"Excluiu cliente compartilhado ID #{id_cliente}")
                self.carregar_tabela_compartilhados()
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível excluir o cliente. Detalhes:\n{e}")