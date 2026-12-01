import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from util.logger import LoggerAuditoria

try:
    from tkcalendar import DateEntry
    TEM_TKCALENDAR = True
except ImportError:
    TEM_TKCALENDAR = False


class FormCanceladoView:
    def __init__(
        self,
        root: tk.Tk,
        tabela_atualizacao=None,
        registro_id=None,
        somente_leitura=False,
        usuario_logado="Sistema"
    ):
        self.root = root
        self.tabela_atualizacao = tabela_atualizacao
        self.registro_id = registro_id
        self.somente_leitura = somente_leitura
        self.usuario_logado = usuario_logado

        # Controle de vínculo com a tabela de origem (para alterar status -> 'Desativado')
        self.id_origem = None
        self.tabela_origem = None

        self.janela = tk.Toplevel(self.root)
        self.janela.title('Gestão de Cancelamento de Cliente')
        self.janela.geometry('980x690')
        self.janela.configure(bg='#e9ecef')
        self.janela.grab_set()
        self.janela.focus_force()

        self.janela.update_idletasks()
        x = (self.janela.winfo_screenwidth() // 2) - (980 // 2)
        y = (self.janela.winfo_screenheight() // 2) - (690 // 2)
        self.janela.geometry(f'+{x}+{y}')

        self.fonte_normal = ('Segoe UI', 10)
        self.fonte_negrito = ('Segoe UI', 9, 'bold')
        self.cinza_escuro = '#495057'
        self.branco = '#ffffff'

        data_hoje = datetime.now().strftime('%d/%m/%Y')

        # === Variável de Busca na Base ===
        self.v_termo_busca_base = tk.StringVar()

        # === Variáveis do Cliente ===
        self.v_mercado = tk.StringVar()
        self.v_tipo_nuvem = tk.StringVar()
        self.v_pod = tk.StringVar(value='0')
        self.v_cliente_razao = tk.StringVar()
        self.v_cnpj_cpf = tk.StringVar()
        self.v_razao_social_antiga = tk.StringVar()
        self.v_cod_ag = tk.StringVar()
        self.v_pasta_rede = tk.StringVar()
        self.v_contato = tk.StringVar()
        self.v_qnt_usuarios = tk.StringVar(value='0')
        self.v_origem = tk.StringVar()
        self.v_telefone = tk.StringVar()
        self.v_email = tk.StringVar()
        self.v_sistemas = tk.StringVar()

        # === Variáveis do Cancelamento ===
        self.v_status = tk.StringVar(value='Cancelamento em Progresso')
        self.v_tipo_banco = tk.StringVar()
        self.v_inicio_cancelamento = tk.StringVar(value=data_hoje)
        self.v_final_cancelamento = tk.StringVar(value=data_hoje)
        self.v_chamado = tk.StringVar()
        self.v_caminho_banco = tk.StringVar()
        self.v_tecnico_responsavel = tk.StringVar(value=self.usuario_logado)
        self.v_status_cancelamento = tk.StringVar(value='Tempo de Segurança')
        self.v_data_criacao = tk.StringVar(value=data_hoje)

        self.ent_inicio = None
        self.ent_final = None
        self.lbl_vinculo = None

        self.construir_interface()
        self.configurar_menu_contexto()

        if self.registro_id:
            self.preencher_dados()
        if self.somente_leitura:
            self.aplicar_somente_leitura()

    def construir_interface(self):
        self.janela.rowconfigure(0, weight=1)
        self.janela.columnconfigure(0, weight=1)

        frame_bg = tk.Frame(self.janela, bg=self.branco, bd=1, relief='solid')
        frame_bg.grid(row=0, column=0, sticky='nsew', padx=15, pady=15)
        frame_bg.columnconfigure(0, weight=1)

        # Cabeçalho
        tk.Label(
            frame_bg,
            text='Registro de Cancelamento de Cliente',
            font=('Segoe UI', 15, 'bold'),
            bg=self.branco,
            fg='#212529'
        ).grid(row=0, column=0, sticky='w', padx=20, pady=(12, 6))

        linha_atual = 1

        # Barra de Busca na Base (exibida apenas ao criar um novo cancelamento)
        if not self.registro_id and not self.somente_leitura:
            frame_busca = tk.LabelFrame(
                frame_bg,
                text=' 🔍 Importar Dados de Cliente Cadastrado na Base ',
                font=self.fonte_negrito,
                bg='#f8f9fa',
                fg='#0d6efd',
                padx=10,
                pady=6
            )
            frame_busca.grid(row=linha_atual, column=0, sticky='ew', padx=20, pady=(0, 8))
            frame_busca.columnconfigure(1, weight=1)

            tk.Label(
                frame_busca,
                text='Cliente ou CNPJ/CPF:',
                font=self.fonte_negrito,
                bg='#f8f9fa',
                fg=self.cinza_escuro
            ).grid(row=0, column=0, padx=(0, 8))

            ent_busca = ttk.Entry(frame_busca, textvariable=self.v_termo_busca_base, font=self.fonte_normal)
            ent_busca.grid(row=0, column=1, sticky='ew', padx=(0, 8), ipady=2)
            ent_busca.bind('<Return>', lambda e: self.abrir_pesquisa_base())

            tk.Button(
                frame_busca,
                text='Buscar na Base',
                font=('Segoe UI', 9, 'bold'),
                bg='#0d6efd',
                fg='white',
                bd=0,
                cursor='hand2',
                command=self.abrir_pesquisa_base
            ).grid(row=0, column=2, ipadx=12, ipady=4)

            self.lbl_vinculo = tk.Label(
                frame_busca,
                text='Nenhum cliente vinculado (pesquise acima para puxar os dados automaticamente).',
                font=('Segoe UI', 9),
                bg='#f8f9fa',
                fg='#6c757d'
            )
            self.lbl_vinculo.grid(row=1, column=0, columnspan=3, sticky='w', pady=(4, 0))
            linha_atual += 1

        # Bloco 1: Dados Cadastrais do Cliente
        self.frame_cliente = tk.LabelFrame(
            frame_bg,
            text=' Dados Cadastrais do Cliente ',
            font=self.fonte_negrito,
            bg=self.branco,
            fg=self.cinza_escuro,
            padx=10,
            pady=6
        )
        self.frame_cliente.grid(row=linha_atual, column=0, sticky='nsew', padx=20, pady=4)
        for c in range(4):
            self.frame_cliente.columnconfigure(c, weight=1)
        self.construir_bloco_cliente()
        linha_atual += 1

        # Bloco 2: Dados Operacionais do Cancelamento
        self.frame_cancelamento = tk.LabelFrame(
            frame_bg,
            text=' Dados Operacionais do Cancelamento ',
            font=self.fonte_negrito,
            bg=self.branco,
            fg=self.cinza_escuro,
            padx=10,
            pady=6
        )
        self.frame_cancelamento.grid(row=linha_atual, column=0, sticky='nsew', padx=20, pady=4)
        for c in range(4):
            self.frame_cancelamento.columnconfigure(c, weight=1)
        self.construir_bloco_cancelamento()
        linha_atual += 1

        frame_bg.rowconfigure(linha_atual, weight=1)

        # Rodapé com botões
        frame_botoes = tk.Frame(frame_bg, bg=self.branco)
        frame_botoes.grid(row=linha_atual + 1, column=0, sticky='e', padx=20, pady=12)

        self.btn_cancelar = tk.Button(
            frame_botoes,
            text='Cancelar',
            font=('Segoe UI', 10, 'bold'),
            bg=self.branco,
            fg='#dc3545',
            bd=1,
            relief='solid',
            cursor='hand2',
            command=self.janela.destroy
        )
        self.btn_cancelar.grid(row=0, column=0, padx=10, ipadx=15, ipady=4)

        self.btn_salvar = tk.Button(
            frame_botoes,
            text='Salvar Cancelamento ✔',
            font=('Segoe UI', 10, 'bold'),
            bg='#198754',
            fg='white',
            bd=0,
            cursor='hand2',
            command=self.salvar_registro
        )
        self.btn_salvar.grid(row=0, column=1, ipadx=15, ipady=5)

    def criar_campo_data(self, pai, var_texto, linha, coluna):
        if TEM_TKCALENDAR:
            campo = DateEntry(
                pai,
                textvariable=var_texto,
                font=self.fonte_normal,
                date_pattern='dd/mm/yyyy',
                state='readonly',
                background='#0d6efd',
                foreground='white',
                borderwidth=1
            )
        else:
            campo = ttk.Entry(pai, textvariable=var_texto, font=self.fonte_normal)

        campo.grid(row=linha, column=coluna, sticky='ew', padx=5, ipady=2)
        return campo

    def construir_bloco_cliente(self):
        f = self.frame_cliente

        # Linha 0 e 1: Razão Social (2 cols) | CNPJ/CPF | Razão Social Antiga
        tk.Label(f, text='Razão Social:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=0, column=0, columnspan=2, sticky='w', padx=5, pady=(2, 1))
        ttk.Entry(f, textvariable=self.v_cliente_razao, font=self.fonte_normal).grid(
            row=1, column=0, columnspan=2, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='CNPJ / CPF:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=0, column=2, sticky='w', padx=5, pady=(2, 1))
        ttk.Entry(f, textvariable=self.v_cnpj_cpf, font=self.fonte_normal).grid(
            row=1, column=2, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Razão Social Antiga:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=0, column=3, sticky='w', padx=5, pady=(2, 1))
        ttk.Entry(f, textvariable=self.v_razao_social_antiga, font=self.fonte_normal).grid(
            row=1, column=3, sticky='ew', padx=5, ipady=2)

        # Linha 2 e 3: Mercado | Tipo de Nuvem | POD | Cod AG
        tk.Label(f, text='Mercado:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=2, column=0, sticky='w', padx=5, pady=(8, 1))
        ttk.Combobox(
            f, textvariable=self.v_mercado, values=['Contábil', 'Corporativo', 'N/A'],
            state='readonly', font=self.fonte_normal
        ).grid(row=3, column=0, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Tipo de Nuvem:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=2, column=1, sticky='w', padx=5, pady=(8, 1))
        ttk.Combobox(
            f, textvariable=self.v_tipo_nuvem, values=['Compartilhada', 'Dedicada', 'Híbrido'],
            state='readonly', font=self.fonte_normal
        ).grid(row=3, column=1, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='POD:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=2, column=2, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_pod, font=self.fonte_normal).grid(
            row=3, column=2, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Cod AG:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=2, column=3, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_cod_ag, font=self.fonte_normal).grid(
            row=3, column=3, sticky='ew', padx=5, ipady=2)

        # Linha 4 e 5: Contato | Telefone | E-mail | Qnt de Usuários
        tk.Label(f, text='Contato:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=4, column=0, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_contato, font=self.fonte_normal).grid(
            row=5, column=0, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Telefone:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=4, column=1, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_telefone, font=self.fonte_normal).grid(
            row=5, column=1, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='E-mail:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=4, column=2, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_email, font=self.fonte_normal).grid(
            row=5, column=2, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Qnt de Usuários:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=4, column=3, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_qnt_usuarios, font=self.fonte_normal).grid(
            row=5, column=3, sticky='ew', padx=5, ipady=2)

        # Linha 6 e 7: Origem | Sistemas | Pasta de Rede (2 cols)
        tk.Label(f, text='Origem:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=6, column=0, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_origem, font=self.fonte_normal).grid(
            row=7, column=0, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Sistemas:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=6, column=1, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_sistemas, font=self.fonte_normal).grid(
            row=7, column=1, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Pasta de Rede:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=6, column=2, columnspan=2, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_pasta_rede, font=self.fonte_normal).grid(
            row=7, column=2, columnspan=2, sticky='ew', padx=5, ipady=2)

    def construir_bloco_cancelamento(self):
        f = self.frame_cancelamento

        # Linha 0 e 1: Status | Status do Cancelamento | Tipo de Banco | N° do Chamado
        tk.Label(f, text='Status:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=0, column=0, sticky='w', padx=5, pady=(2, 1))
        ttk.Combobox(
            f, textvariable=self.v_status,
            values=['Cancelado', 'Cancelamento em Progresso', 'Reativado', 'Desativado', 'Ativo'],
            state='readonly', font=self.fonte_normal
        ).grid(row=1, column=0, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Status do Cancelamento:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=0, column=1, sticky='w', padx=5, pady=(2, 1))
        ttk.Combobox(
            f, textvariable=self.v_status_cancelamento,
            values=['Tempo de Segurança', 'Desativado Total'],
            state='readonly', font=self.fonte_normal
        ).grid(row=1, column=1, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='Tipo de Banco:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=0, column=2, sticky='w', padx=5, pady=(2, 1))
        ttk.Combobox(
            f, textvariable=self.v_tipo_banco,
            values=['MSSQL', 'Firebird', 'PostgreSQL', 'N/A'],
            state='readonly', font=self.fonte_normal
        ).grid(row=1, column=2, sticky='ew', padx=5, ipady=2)

        tk.Label(f, text='N° do Chamado:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=0, column=3, sticky='w', padx=5, pady=(2, 1))
        ttk.Entry(f, textvariable=self.v_chamado, font=self.fonte_normal).grid(
            row=1, column=3, sticky='ew', padx=5, ipady=2)

        # Linha 2 e 3: Início Cancelamento | Final Cancelamento | Técnico Responsável (2 cols, readonly)
        tk.Label(f, text='Início do Cancelamento:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=2, column=0, sticky='w', padx=5, pady=(8, 1))
        self.ent_inicio = self.criar_campo_data(f, self.v_inicio_cancelamento, linha=3, coluna=0)

        tk.Label(f, text='Final do Cancelamento:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=2, column=1, sticky='w', padx=5, pady=(8, 1))
        self.ent_final = self.criar_campo_data(f, self.v_final_cancelamento, linha=3, coluna=1)

        tk.Label(f, text='Técnico Responsável (Sessão Atual):', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=2, column=2, columnspan=2, sticky='w', padx=5, pady=(8, 1))
        ent_tec = ttk.Entry(f, textvariable=self.v_tecnico_responsavel, font=self.fonte_normal, state='readonly')
        ent_tec.grid(row=3, column=2, columnspan=2, sticky='ew', padx=5, ipady=2)

        # Linha 4 e 5: Caminho do Banco de Dados (4 cols)
        tk.Label(f, text='Caminho do Banco de Dados:', font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro).grid(
            row=4, column=0, columnspan=4, sticky='w', padx=5, pady=(8, 1))
        ttk.Entry(f, textvariable=self.v_caminho_banco, font=self.fonte_normal).grid(
            row=5, column=0, columnspan=4, sticky='ew', padx=5, ipady=2)

    # ==========================================
    # BUSCA E AUTO-PREENCHIMENTO DA BASE ATIVA
    # ==========================================
    def abrir_pesquisa_base(self):
        termo = self.v_termo_busca_base.get().strip()
        if not termo:
            messagebox.showwarning('Aviso', 'Digite parte da Razão Social ou CNPJ/CPF para pesquisar na base.', parent=self.janela)
            return

        from dao.cliente_cancelado_dao import ClienteCanceladoDAO
        dao = ClienteCanceladoDAO()
        resultados = dao.buscar_clientes_para_cancelamento(termo)

        if not resultados:
            messagebox.showinfo('Sem Resultados', f"Nenhum cliente encontrado na base ativa para '{termo}'.", parent=self.janela)
            return

        popup = tk.Toplevel(self.janela)
        popup.title('Selecionar Cliente da Base')
        popup.geometry('760x360')
        popup.configure(bg=self.branco)
        popup.grab_set()
        popup.focus_force()

        popup.update_idletasks()
        x = (popup.winfo_screenwidth() // 2) - (760 // 2)
        y = (popup.winfo_screenheight() // 2) - (360 // 2)
        popup.geometry(f'+{x}+{y}')

        tk.Label(
            popup,
            text='Selecione o cliente abaixo (duplo clique ou botão Selecionar):',
            font=('Segoe UI', 10, 'bold'),
            bg=self.branco,
            fg='#212529'
        ).pack(anchor='w', padx=15, pady=(12, 6))

        frame_tab = tk.Frame(popup, bg=self.branco)
        frame_tab.pack(fill='both', expand=True, padx=15, pady=5)
        frame_tab.rowconfigure(0, weight=1)
        frame_tab.columnconfigure(0, weight=1)

        cols = ('Idx', 'Ambiente', 'Razão Social', 'CNPJ/CPF', 'Status Atual')
        larguras = [45, 120, 310, 150, 100]
        tree = ttk.Treeview(frame_tab, columns=cols, show='headings', selectmode='browse')
        tree.grid(row=0, column=0, sticky='nsew')

        for i, col in enumerate(cols):
            tree.heading(col, text=col)
            tree.column(col, width=larguras[i], anchor='center')

        sb = ttk.Scrollbar(frame_tab, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        sb.grid(row=0, column=1, sticky='ns')

        for idx, item in enumerate(resultados):
            ambiente_nome = 'Compartilhada' if item['tabela_origem'] == 'clientes_compartilhados' else 'Dedicada'
            tree.insert('', 'end', values=(
                idx,
                ambiente_nome,
                item['cliente_razao'],
                item['cnpj_cpf'],
                item['status_atual']
            ))

        def confirmar_selecao(event=None):
            sel = tree.selection()
            if not sel:
                messagebox.showwarning('Aviso', 'Selecione um cliente na lista.', parent=popup)
                return
            idx_escolhido = int(tree.item(sel)['values'][0])
            dados = resultados[idx_escolhido]
            self.aplicar_dados_importados(dados)
            popup.destroy()

        tree.bind('<Double-1>', confirmar_selecao)

        frame_btn = tk.Frame(popup, bg=self.branco)
        frame_btn.pack(fill='x', padx=15, pady=10)
        tk.Button(
            frame_btn,
            text='Selecionar Cliente ✔',
            font=('Segoe UI', 10, 'bold'),
            bg='#198754',
            fg='white',
            bd=0,
            cursor='hand2',
            command=confirmar_selecao
        ).pack(side='right', ipadx=14, ipady=4)

    def aplicar_dados_importados(self, d):
        self.id_origem = d['id_origem']
        self.tabela_origem = d['tabela_origem']

        self.v_mercado.set(d['mercado'] or 'N/A')
        self.v_tipo_nuvem.set(d['tipo_nuvem'] or ('Compartilhada' if self.tabela_origem == 'clientes_compartilhados' else 'Dedicada'))
        self.v_pod.set(str(d['pod'] if d['pod'] is not None else 0))
        self.v_cliente_razao.set(d['cliente_razao'])
        self.v_cnpj_cpf.set(d['cnpj_cpf'])
        self.v_razao_social_antiga.set(d['razao_social_antiga'])
        self.v_cod_ag.set(d['cod_ag'])
        self.v_pasta_rede.set(d['pasta_rede'])
        self.v_contato.set(d['contato'])
        self.v_qnt_usuarios.set(str(d['qnt_usuarios'] if d['qnt_usuarios'] is not None else 0))
        self.v_origem.set(d['origem'])
        self.v_telefone.set(d['telefone'])
        self.v_email.set(d['email'])
        self.v_sistemas.set(d['sistemas'])
        if d['tipo_banco']:
            self.v_tipo_banco.set(d['tipo_banco'])
        if d['caminho_banco']:
            self.v_caminho_banco.set(d['caminho_banco'])

        if self.lbl_vinculo:
            if self.tabela_origem == 'clientes_compartilhados':
                texto_vinc = f"✔ Vinculado à Nuvem Compartilhada (ID #{self.id_origem}): status lá será atualizado para 'Desativado' ao salvar."
            else:
                texto_vinc = f"✔ Dados importados da Nuvem Dedicada (ID #{self.id_origem}). Complete os campos restantes."
            self.lbl_vinculo.config(text=texto_vinc, fg='#198754')

    # ==========================================
    # CARREGAR, BLOQUEAR E SALVAR
    # ==========================================
    def _definir_data_widget(self, widget, var_texto, valor_str):
        if not valor_str:
            var_texto.set('')
            return
        if TEM_TKCALENDAR and isinstance(widget, DateEntry):
            try:
                widget.set_date(valor_str)
            except ValueError:
                var_texto.set(valor_str)
        else:
            var_texto.set(valor_str)

    def preencher_dados(self):
        from dao.cliente_cancelado_dao import ClienteCanceladoDAO
        dao = ClienteCanceladoDAO()
        r = dao.buscar_por_id(self.registro_id)
        if not r:
            return

        self.janela.title(f'Editar Cancelamento - {r.cliente_razao}')

        self.v_mercado.set(r.mercado)
        self.v_tipo_nuvem.set(r.tipo_nuvem)
        self.v_pod.set(str(r.pod))
        self.v_cliente_razao.set(r.cliente_razao)
        self.v_cnpj_cpf.set(r.cnpj_cpf)
        self.v_razao_social_antiga.set(r.razao_social_antiga)
        self.v_cod_ag.set(r.cod_ag)
        self.v_pasta_rede.set(r.pasta_rede)
        self.v_contato.set(r.contato)
        self.v_qnt_usuarios.set(str(r.qnt_usuarios))
        self.v_origem.set(r.origem)
        self.v_telefone.set(r.telefone)
        self.v_email.set(r.email)
        self.v_sistemas.set(r.sistemas)
        self.v_status.set(r.status)
        self.v_tipo_banco.set(r.tipo_banco)
        self._definir_data_widget(self.ent_inicio, self.v_inicio_cancelamento, r.inicio_cancelamento)
        self._definir_data_widget(self.ent_final, self.v_final_cancelamento, r.final_cancelamento)
        self.v_chamado.set(r.chamado)
        self.v_caminho_banco.set(r.caminho_banco)
        self.v_tecnico_responsavel.set(r.tecnico_responsavel or self.usuario_logado)
        self.v_status_cancelamento.set(r.status_cancelamento)
        if r.data_criacao:
            self.v_data_criacao.set(r.data_criacao)

    def _bloquear_container(self, container):
        for child in container.winfo_children():
            if isinstance(child, (tk.Entry, ttk.Entry)) and not isinstance(child, ttk.Combobox):
                # Permite selecionar e copiar, mas bloqueia edição
                child.config(state='readonly')
            else:
                try:
                    child.config(state='disabled')
                except tk.TclError:
                    pass

    def aplicar_somente_leitura(self):
        self.janela.title('Detalhes do Cancelamento - Somente Leitura')
        self.btn_salvar.grid_remove()
        self.btn_cancelar.config(text='Fechar')

        self._bloquear_container(self.frame_cliente)
        self._bloquear_container(self.frame_cancelamento)

    def salvar_registro(self):
        cliente_razao = self.v_cliente_razao.get().strip()
        cnpj_cpf = self.v_cnpj_cpf.get().strip()
        mercado = self.v_mercado.get().strip()
        tipo_nuvem = self.v_tipo_nuvem.get().strip()
        pod_str = self.v_pod.get().strip() or '0'
        qnt_str = self.v_qnt_usuarios.get().strip() or '0'
        status = self.v_status.get().strip()
        status_canc = self.v_status_cancelamento.get().strip()
        tipo_banco = self.v_tipo_banco.get().strip()
        inicio_canc = self.v_inicio_cancelamento.get().strip()
        final_canc = self.v_final_cancelamento.get().strip()
        chamado = self.v_chamado.get().strip()
        caminho_banco = self.v_caminho_banco.get().strip()
        tecnico = self.v_tecnico_responsavel.get().strip() or self.usuario_logado

        validacoes = [
            (cliente_razao, 'O campo Razão Social é obrigatório.'),
            (cnpj_cpf, 'O campo CNPJ / CPF é obrigatório.'),
            (mercado, 'Selecione o Mercado.'),
            (tipo_nuvem, 'Selecione o Tipo de Nuvem.'),
            (status, 'Selecione o Status.'),
            (status_canc, 'Selecione o Status do Cancelamento.'),
            (tipo_banco, 'Selecione o Tipo de Banco.'),
            (chamado, 'Informe o N° do Chamado.'),
            (inicio_canc, 'Selecione a data de Início do Cancelamento.'),
            (final_canc, 'Selecione a data Final do Cancelamento.')
        ]

        for valor, mensagem in validacoes:
            if not valor:
                messagebox.showwarning('Aviso', mensagem, parent=self.janela)
                return

        if not pod_str.isdigit():
            messagebox.showwarning('Aviso', 'O campo POD deve conter apenas números.', parent=self.janela)
            return

        if not qnt_str.isdigit():
            messagebox.showwarning('Aviso', 'O campo Qnt de Usuários deve conter apenas números.', parent=self.janela)
            return

        from models.cliente_cancelado import ClienteCancelado
        from dao.cliente_cancelado_dao import ClienteCanceladoDAO

        registro = ClienteCancelado(
            id_registro=self.registro_id if self.registro_id else 0,
            mercado=mercado,
            tipo_nuvem=tipo_nuvem,
            pod=int(pod_str),
            cliente_razao=cliente_razao,
            cnpj_cpf=cnpj_cpf,
            razao_social_antiga=self.v_razao_social_antiga.get().strip(),
            cod_ag=self.v_cod_ag.get().strip(),
            pasta_rede=self.v_pasta_rede.get().strip(),
            contato=self.v_contato.get().strip(),
            qnt_usuarios=int(qnt_str),
            origem=self.v_origem.get().strip(),
            telefone=self.v_telefone.get().strip(),
            email=self.v_email.get().strip(),
            sistemas=self.v_sistemas.get().strip(),
            status=status,
            tipo_banco=tipo_banco,
            inicio_cancelamento=inicio_canc,
            final_cancelamento=final_canc,
            chamado=chamado,
            caminho_banco=caminho_banco,
            tecnico_responsavel=tecnico,
            status_cancelamento=status_canc,
            data_criacao=self.v_data_criacao.get().strip(),
            criado_por=self.usuario_logado
        )

        try:
            dao = ClienteCanceladoDAO()
            dao.salvar(registro, id_origem=self.id_origem, tabela_origem=self.tabela_origem)

            msg_extra = ""
            if self.id_origem and self.tabela_origem == 'clientes_compartilhados':
                msg_extra = "\nO status do cliente na Nuvem Compartilhada foi alterado para 'Desativado'."
            
            acao_log = "EDICAO_CANCELAMENTO" if self.registro_id else "CANCELAMENTO_REGISTRADO"
            LoggerAuditoria.registrar(self.usuario_logado, acao_log, f"Cliente '{cliente_razao}' | Chamado: {chamado}")
            
            messagebox.showinfo('Sucesso', f'Cancelamento salvo com sucesso!{msg_extra}', parent=self.janela)
            
            if self.tabela_atualizacao:
                self.tabela_atualizacao()
            self.janela.destroy()
        except Exception as e:
            messagebox.showerror('Erro', f'Não foi possível salvar o cancelamento:\n{e}', parent=self.janela)

    # ==========================================
    # MENU DE CONTEXTO (COPIAR / COLAR)
    # ==========================================
    def configurar_menu_contexto(self):
        self.menu_contexto = tk.Menu(self.janela, tearoff=0)
        self.menu_contexto.add_command(label='Recortar', command=self.recortar_texto)
        self.menu_contexto.add_command(label='Copiar', command=self.copiar_texto)
        self.menu_contexto.add_command(label='Colar', command=self.colar_texto)
        self.janela.bind_class('TEntry', '<Button-3>', self.mostrar_menu_contexto)
        self.janela.bind_class('Entry', '<Button-3>', self.mostrar_menu_contexto)
        self.janela.bind_class('TCombobox', '<Button-3>', self.mostrar_menu_contexto)

    def mostrar_menu_contexto(self, event):
        self.widget_atual = event.widget
        self.widget_atual.focus()

        estado_edicao = 'disabled' if self.somente_leitura else 'normal'
        self.menu_contexto.entryconfig('Recortar', state=estado_edicao)
        self.menu_contexto.entryconfig('Colar', state=estado_edicao)

        self.menu_contexto.tk_popup(event.x_root, event.y_root)

    def copiar_texto(self):
        try:
            texto = self.widget_atual.selection_get()
        except tk.TclError:
            try:
                texto = self.widget_atual.get()
            except Exception:
                return

        if texto:
            self.janela.clipboard_clear()
            self.janela.clipboard_append(texto)

    def colar_texto(self):
        try:
            texto = self.janela.clipboard_get()
            if self.widget_atual.select_present():
                self.widget_atual.delete(tk.SEL_FIRST, tk.SEL_LAST)
            self.widget_atual.insert(tk.INSERT, texto)
        except tk.TclError:
            pass

    def recortar_texto(self):
        try:
            texto = self.widget_atual.selection_get()
            self.janela.clipboard_clear()
            self.janela.clipboard_append(texto)
            self.widget_atual.delete(tk.SEL_FIRST, tk.SEL_LAST)
        except tk.TclError:
            pass