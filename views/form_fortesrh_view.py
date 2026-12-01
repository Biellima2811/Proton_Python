import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from util.logger import LoggerAuditoria
try:
    from tkcalendar import DateEntry
    TEM_TKCALENDAR = True
except ImportError:
    TEM_TKCALENDAR = False

class FormFortesRHView:
    def __init__(
            self,
            root: tk.Tk,
            tipo_ambiente = 'Dedicado',
            tabela_atualizacao=None,
            registro_id=None,
            somente_leitura=False,
            usuario_logado='Sistema'
            ):
        self.root = root
        self.tipo_ambiente = tipo_ambiente
        self.tabela_atualizacao = tabela_atualizacao
        self.registro_id = registro_id
        self.somente_leitura = somente_leitura
        self.usuario_logado = usuario_logado

        # Se for edição ou detalhe, busca o registro antes para garantir o tipo_ambiente correto
        self.registro_carregado = None
        if self.registro_id:
            from dao.fortes_rh_dao import FortesRHDAO
            dao = FortesRHDAO()
            self.registro_carregado = dao.buscar_por_id(self.registro_id)

            if self.registro_carregado and self.registro_carregado.tipo_ambiente:
                self.tipo_ambiente = self.registro_carregado.tipo_ambiente

        self.janela = tk.Toplevel(self.root)
        self.janela.title(f'FortesRH - Ambiente {self.tipo_ambiente}')
        self.janela.geometry('820x520')
        self.janela.configure(bg='#e9ecef')
        self.janela.grab_set()
        self.janela.focus_force()

        # Centralizar janela
        self.janela.update_idletasks()
        x = (self.janela.winfo_screenwidth() // 2) - (820 // 2)
        y = (self.janela.winfo_screenheight() // 2) - (520 // 2)
        self.janela.geometry(f'+{x}+{y}')

        # Fontes e Cores padronizadas
        self.fonte_normal = ('Segoe UI', 10)
        self.fonte_negrito = ('Segoe UI', 9, 'bold')
        self.cinza_escuro = '#495057'
        self.branco = '#ffffff'

        # === Variáveis Comuns ===
        data_hoje = datetime.now().strftime('%d/%m/%Y')
        self.v_data_criacao = tk.StringVar(value=data_hoje)
        self.v_cliente = tk.StringVar()
        self.v_url_acesso = tk.StringVar()

        # === Variáveis Dedicado ===
        self.v_usuario_db = tk.StringVar()
        self.v_senha_db = tk.StringVar()
        self.v_load_balance = tk.StringVar()
        self.v_ip_load_balance = tk.StringVar()
        self.v_versao = tk.StringVar()

        # === Variáveis Compartilhado ===
        self.v_status = tk.StringVar()
        self.v_cnpj_cpf = tk.StringVar()
        self.v_servidor_app = tk.StringVar()
        self.v_banco_dados = tk.StringVar()
        self.v_pasta_web = tk.StringVar()
        self.v_web_aplication = tk.StringVar()

        self.ent_data = None

        self.construir_interface()
        self.configurar_menu_contexto()

        if self.registro_carregado:
            self.preencher_dados()
        if self.somente_leitura:
            self.aplicar_somente_leitura()

    def construir_interface(self):
        self.janela.rowconfigure(0, weight=1)
        self.janela.columnconfigure(0, weight=1)

        frame_bg = tk.Frame(self.janela, bg=self.branco, bd=1, relief='solid')
        frame_bg.grid(row=0, column=0, sticky='nsew', padx=15, pady=15)
        frame_bg.columnconfigure(0, weight=1)
        frame_bg.rowconfigure(1, weight=1)

        # Cabeçalho
        titulo_texto = f'Gestão FortesRH - Ambiente {self.tipo_ambiente}'
        tk.Label(frame_bg, text=titulo_texto, font=('Segoe UI', 16, 'bold'),
                 bg=self.branco, fg='#212529').grid(row=0, column=0, sticky='w', padx=20, pady=(15, 10))

        # Área dos campos
        self.frame_campos = tk.Frame(frame_bg, bg=self.branco)
        self.frame_campos.grid(row=1, column=0, sticky='nsew', padx=20, pady=5)

        if self.tipo_ambiente.lower() == 'dedicado':
            self.construir_campos_amb_dedicado()
        else:
            self.construir_campos_amb_compartilhado()

        # Rodapé com botões
        frame_botoes_rodape = tk.Frame(frame_bg, bg=self.branco)
        frame_botoes_rodape.grid(row=2, column=0, sticky='e', padx=20, pady=15)

        self.btn_cancelar = tk.Button(
            frame_botoes_rodape,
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
            frame_botoes_rodape,
            text='Salvar Cadastro ✔',
            font=('Segoe UI', 10, 'bold'),
            bg='#198754',
            fg='white',
            bd=0,
            cursor='hand2',
            command=self.salvar_registro
        )
        self.btn_salvar.grid(row=0, column=1, ipadx=15, ipady=5)

    def criar_campo_data(self, pai, row, col):
        """Cria um DateEntry (calendário) somente seleção ou Entry como fallback."""
        if TEM_TKCALENDAR:
            campo = DateEntry(
                pai,
                textvariable=self.v_data_criacao,
                font=self.fonte_normal,
                date_pattern='dd/mm/yyyy',
                state='readonly',
                background='#0d6efd',
                foreground='white',
                borderwidth=1
            )
        else:
            campo = ttk.Entry(pai, textvariable=self.v_data_criacao, font=self.fonte_normal)

        campo.grid(row=row, column=col, sticky='ew', padx=5, ipady=3)
        return campo

    # ==========================================
    # CAMPOS: FORTESRH DEDICADO
    # ==========================================
    def construir_campos_amb_dedicado(self):
        self.frame_campos.columnconfigure(0, weight=1)
        self.frame_campos.columnconfigure(1, weight=1)

        # Linha 0 e 1: Cliente | Data de Criação
        tk.Label(self.frame_campos, text='Cliente:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=0, column=0, sticky='w', padx=5, pady=(8, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_cliente, font=self.fonte_normal).grid(
            row=1, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.frame_campos, text='Data de Criação:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=0, column=1, sticky='w', padx=5, pady=(8, 2))
        self.ent_data = self.criar_campo_data(self.frame_campos, row=1, col=1)

        # Linha 2 e 3: User | Senha
        tk.Label(self.frame_campos, text='User:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=2, column=0, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_usuario_db, font=self.fonte_normal).grid(
            row=3, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.frame_campos, text='Senha:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=2, column=1, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_senha_db, font=self.fonte_normal).grid(
            row=3, column=1, sticky='ew', padx=5, ipady=3)

        # Linha 4 e 5: Link de Acesso (ocupa as 2 colunas)
        tk.Label(self.frame_campos, text='Link de Acesso:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=4, column=0, columnspan=2, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_url_acesso, font=self.fonte_normal).grid(
            row=5, column=0, columnspan=2, sticky='ew', padx=5, ipady=3)

        # Linha 6 e 7: Load Balance | IP Load Balance
        tk.Label(self.frame_campos, text='Load Balance:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=6, column=0, sticky='w', padx=5, pady=(12, 2))
        ttk.Combobox(
            self.frame_campos,
            textvariable=self.v_load_balance,
            values=['Sim', 'Não'],
            state='readonly',
            font=self.fonte_normal
        ).grid(row=7, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.frame_campos, text='IP Load Balance:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=6, column=1, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_ip_load_balance, font=self.fonte_normal).grid(
            row=7, column=1, sticky='ew', padx=5, ipady=3)

        # Linha 8 e 9: Versão 2.0
        tk.Label(self.frame_campos, text='Versão 2.0:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=8, column=0, sticky='w', padx=5, pady=(12, 2))
        ttk.Combobox(
            self.frame_campos,
            textvariable=self.v_versao,
            values=['Atualizado', 'Pendente', 'N/A'],
            state='readonly',
            font=self.fonte_normal
        ).grid(row=9, column=0, sticky='ew', padx=5, ipady=3)

    # ==========================================
    # CAMPOS: FORTESRH COMPARTILHADO
    # ==========================================
    def construir_campos_amb_compartilhado(self):
        self.frame_campos.columnconfigure(0, weight=1)
        self.frame_campos.columnconfigure(1, weight=1)

        # Linha 0 e 1: Razão Social | CNPJ / CPF
        tk.Label(self.frame_campos, text='Razão Social:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=0, column=0, sticky='w', padx=5, pady=(8, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_cliente, font=self.fonte_normal).grid(
            row=1, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.frame_campos, text='CNPJ / CPF:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=0, column=1, sticky='w', padx=5, pady=(8, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_cnpj_cpf, font=self.fonte_normal).grid(
            row=1, column=1, sticky='ew', padx=5, ipady=3)

        # Linha 2 e 3: Status | Data de Inclusão
        tk.Label(self.frame_campos, text='Status:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=2, column=0, sticky='w', padx=5, pady=(12, 2))
        ttk.Combobox(
            self.frame_campos,
            textvariable=self.v_status,
            values=['Ativo', 'Desativado', 'Pendente', 'Cancelado'],
            state='readonly',
            font=self.fonte_normal
        ).grid(row=3, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.frame_campos, text='Data de Inclusão:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=2, column=1, sticky='w', padx=5, pady=(12, 2))
        self.ent_data = self.criar_campo_data(self.frame_campos, row=3, col=1)

        # Linha 4 e 5: Servidor de APP (IP) | Banco de Dados (Nome)
        tk.Label(self.frame_campos, text='Servidor de APP (IP):', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=4, column=0, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_servidor_app, font=self.fonte_normal).grid(
            row=5, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.frame_campos, text='Banco de Dados (Nome):', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=4, column=1, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_banco_dados, font=self.fonte_normal).grid(
            row=5, column=1, sticky='ew', padx=5, ipady=3)

        # Linha 6 e 7: Nome da Pasta | Webaplication
        tk.Label(self.frame_campos, text='Nome da Pasta:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=6, column=0, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_pasta_web, font=self.fonte_normal).grid(
            row=7, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.frame_campos, text='Webaplication:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=6, column=1, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_web_aplication, font=self.fonte_normal).grid(
            row=7, column=1, sticky='ew', padx=5, ipady=3)

        # Linha 8 e 9: URL de Acesso (ocupa as 2 colunas)
        tk.Label(self.frame_campos, text='URL de Acesso:', font=self.fonte_negrito,
                 bg=self.branco, fg=self.cinza_escuro).grid(row=8, column=0, columnspan=2, sticky='w', padx=5, pady=(12, 2))
        ttk.Entry(self.frame_campos, textvariable=self.v_url_acesso, font=self.fonte_normal).grid(
            row=9, column=0, columnspan=2, sticky='ew', padx=5, ipady=3)

    # ==========================================
    # CARREGAR, BLOQUEAR E SALVAR
    # ==========================================
    def preencher_dados(self):
        r = self.registro_carregado
        self.janela.title(f'Editar FortesRH ({self.tipo_ambiente}) - {r.cliente}')

        if r.data_criacao:
            if TEM_TKCALENDAR and isinstance(self.ent_data, DateEntry):
                try:
                    self.ent_data.set_date(r.data_criacao)
                except ValueError:
                    self.v_data_criacao.set(r.data_criacao)
            else:
                self.v_data_criacao.set(r.data_criacao)

        self.v_cliente.set(r.cliente)
        self.v_url_acesso.set(r.url_acesso)

        if self.tipo_ambiente.lower() == 'dedicado':
            self.v_usuario_db.set(r.usuario_db)
            self.v_senha_db.set(r.senha_db)
            self.v_load_balance.set(r.load_balance)
            self.v_ip_load_balance.set(r.ip_load_balance)
            self.v_versao.set(r.versao)
        else:
            self.v_status.set(r.status)
            self.v_cnpj_cpf.set(r.cnpj_cpf)
            self.v_servidor_app.set(r.servidor_app)
            self.v_banco_dados.set(r.banco_dados)
            self.v_pasta_web.set(r.pasta_web)
            self.v_web_aplication.set(r.web_aplication)

    def aplicar_somente_leitura(self):
        self.janela.title(f'Detalhes FortesRH ({self.tipo_ambiente}) - Somente Leitura')
        self.btn_salvar.grid_remove()
        self.btn_cancelar.config(text='Fechar')

        for child in self.frame_campos.winfo_children():
            if isinstance(child, (tk.Entry, ttk.Entry)) and not isinstance(child, ttk.Combobox):
                # Permite selecionar e copiar, mas bloqueia edição
                child.config(state='readonly')
            else:
                try:
                    child.config(state='disabled')
                except tk.TclError:
                    pass

    def salvar_registro(self):
        cliente = self.v_cliente.get().strip()
        data_criacao = self.v_data_criacao.get().strip()
        url_acesso = self.v_url_acesso.get().strip()

        validacoes_comuns = [
            (cliente, 'O campo Cliente / Razão Social é obrigatório.'),
            (data_criacao, 'O campo Data é obrigatório.'),
            (url_acesso, 'O campo Link / URL de Acesso é obrigatório.')
        ]

        for valor, mensagem in validacoes_comuns:
            if not valor:
                messagebox.showwarning('Aviso', mensagem, parent=self.janela)
                return

        from models.fortes_rh import FortesRH
        from dao.fortes_rh_dao import FortesRHDAO

        if self.tipo_ambiente.lower() == 'dedicado':
            usuario_db = self.v_usuario_db.get().strip()
            senha_db = self.v_senha_db.get().strip()
            load_balance = self.v_load_balance.get().strip()
            ip_lb = self.v_ip_load_balance.get().strip()
            versao = self.v_versao.get().strip()

            validacoes_dedicado = [
                (usuario_db, 'O campo User é obrigatório.'),
                (senha_db, 'O campo Senha é obrigatório.'),
                (load_balance, 'Selecione se possui Load Balance (Sim / Não).'),
                (versao, 'Selecione a Versão 2.0.')
            ]

            for valor, mensagem in validacoes_dedicado:
                if not valor:
                    messagebox.showwarning('Aviso', mensagem, parent=self.janela)
                    return

            if load_balance == 'Sim' and not ip_lb:
                messagebox.showwarning('Aviso', 'Informe o IP do Load Balance.', parent=self.janela)
                return

            registro = FortesRH(
                id_registro=self.registro_id if self.registro_id else 0,
                tipo_ambiente='Dedicado',
                cliente=cliente,
                url_acesso=url_acesso,
                usuario_db=usuario_db,
                senha_db=senha_db,
                load_balance=load_balance,
                ip_load_balance=ip_lb,
                versao=versao,
                data_criacao=data_criacao,
                criado_por=self.usuario_logado
            )
        else:
            status = self.v_status.get().strip()
            cnpj_cpf = self.v_cnpj_cpf.get().strip()
            servidor_app = self.v_servidor_app.get().strip()
            banco_dados = self.v_banco_dados.get().strip()
            pasta_web = self.v_pasta_web.get().strip()
            web_aplication = self.v_web_aplication.get().strip()

            validacoes_compartilhado = [
                (status, 'Selecione o Status do cliente.'),
                (cnpj_cpf, 'O campo CNPJ / CPF é obrigatório.'),
                (servidor_app, 'Informe o IP do Servidor de APP.'),
                (banco_dados, 'O campo Banco de Dados é obrigatório.'),
                (pasta_web, 'O campo Nome da Pasta é obrigatório.'),
                (web_aplication, 'O campo Webaplication é obrigatório.')
            ]

            for valor, mensagem in validacoes_compartilhado:
                if not valor:
                    messagebox.showwarning('Aviso', mensagem, parent=self.janela)
                    return

            registro = FortesRH(
                id_registro=self.registro_id if self.registro_id else 0,
                tipo_ambiente='Compartilhado',
                cliente=cliente,
                cnpj_cpf=cnpj_cpf,
                status=status,
                data_criacao=data_criacao,
                servidor_app=servidor_app,
                banco_dados=banco_dados,
                pasta_web=pasta_web,
                web_aplication=web_aplication,
                url_acesso=url_acesso,
                criado_por=self.usuario_logado
            )

        try:
            dao = FortesRHDAO()
            dao.salvar(registro)
            acao_log = "EDICAO_FORTESRH" if self.registro_id else "CADASTRO_FORTESRH"
            LoggerAuditoria.registrar(self.usuario_logado, acao_log, f"Cliente '{cliente}' ({self.tipo_ambiente})")
            messagebox.showinfo('Sucesso', f'Registro FortesRH ({self.tipo_ambiente}) salvo com sucesso!', parent=self.janela)
            if self.tabela_atualizacao:
                self.tabela_atualizacao()
            self.janela.destroy()
        except Exception as e:
            messagebox.showerror('Erro', f'Não foi possível salvar:\n{e}', parent=self.janela)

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

        # No modo somente leitura, desativa Recortar e Colar, mas mantém Copiar ativo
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