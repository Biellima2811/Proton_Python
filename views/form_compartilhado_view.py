import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import re
from util.logger import LoggerAuditoria

class FormCompartilhadoView:
    def __init__(self, root: tk.Tk, tabela_atualizacao=None, cliente_id=None, somente_leitura=False, usuario_logado="Sistema"):
        self.root = root
        self.tabela_atualizacao = tabela_atualizacao
        self.cliente_id = cliente_id
        self.somente_leitura = somente_leitura
        self.usuario_logado = usuario_logado

        self.janela = tk.Toplevel(self.root)
        self.janela.title('Cadastro Cliente Compartilhado')
        self.janela.geometry('1100x750')
        self.janela.configure(bg='#e9ecef')
        self.janela.grab_set()
        self.janela.focus_force()

        self.janela.update_idletasks()
        x = (self.janela.winfo_screenwidth() // 2) - (1100 // 2)
        y = (self.janela.winfo_screenheight() // 2) - (750 // 2)
        self.janela.geometry(f'+{x}+{y}')

        # Fontes e Cores padronizados
        self.fonte_normal = ('Segoe UI', 10)
        self.fonte_negrito = ('Segoe UI', 9, 'bold')
        self.cinza_azulado_escuro = '#495057'
        self.branca_pura = '#ffffff'

        # === Variáveis Aba 1 (Dados Principais) ===
        self.v_razao = tk.StringVar()
        self.v_cnpj_cpf = tk.StringVar()
        self.v_mercado = tk.StringVar()
        self.v_tipo_nuvem = tk.StringVar()
        self.v_pod = tk.StringVar()
        self.v_razao_antiga = tk.StringVar()
        self.v_cod_ag = tk.StringVar()
        self.v_pasta_de_rede = tk.StringVar()
        self.v_contato = tk.StringVar()
        self.v_qnt_usuarios = tk.StringVar(value="0")
        self.v_origem = tk.StringVar()
        self.v_telefone = tk.StringVar()
        self.v_email = tk.StringVar()
        self.v_sistemas = tk.StringVar()
        self.v_status = tk.StringVar()
        self.v_tipo_banco = tk.StringVar()
        self.v_valor_seguro = tk.StringVar(value="N/A")

        # === Variáveis Aba 2 (Bancos de Dados) ===
        self.v_b_sgbd = tk.StringVar()
        self.v_b_ip_servidor = tk.StringVar()
        self.v_b_nome_banco = tk.StringVar()
        self.v_b_caminho_de_pasta_banco = tk.StringVar()
        self.v_b_usuario = tk.StringVar()
        self.v_b_senha = tk.StringVar()

        # === Variáveis Aba 3 (Usuários) ===
        self.v_usuarios_email = tk.StringVar()

        # === Variáveis Aba 4 (WebServices) ===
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
            self.carregar_dados()
        if self.somente_leitura:
            self.aplicar_somente_leitura()
        else:
            self.sugerir_proxima_porta_ws()

    def construir_interface(self):
        self.janela.rowconfigure(0, weight=1)
        self.janela.columnconfigure(0, weight=1)

        frame_bg = tk.Frame(self.janela, bg=self.branca_pura, bd=1, relief='solid')
        frame_bg.grid(row=0, column=0, sticky='nsew', padx=15, pady=15)
        frame_bg.columnconfigure(0, weight=1)
        frame_bg.rowconfigure(1, weight=1)

        tk.Label(
            frame_bg,
            text='Gestão de Clientes - Nuvem Compartilhada',
            font=('Segoe UI', 18, 'bold'),
            bg=self.branca_pura,
            fg="#212529"
        ).grid(row=0, column=0, sticky='w', padx=20, pady=15)

        self.notebook = ttk.Notebook(frame_bg)
        self.notebook.grid(row=1, column=0, sticky='nsew', padx=20)

        self.aba1 = tk.Frame(self.notebook, bg=self.branca_pura)
        self.aba2 = tk.Frame(self.notebook, bg=self.branca_pura)
        self.aba3 = tk.Frame(self.notebook, bg=self.branca_pura)
        self.aba4 = tk.Frame(self.notebook, bg=self.branca_pura)

        self.notebook.add(self.aba1, text='  Dados Principais  ')
        self.notebook.add(self.aba2, text='  Bancos de Dados  ')
        self.notebook.add(self.aba3, text='  Usuários  ')
        self.notebook.add(self.aba4, text='  WebServices  ')

        self.construir_aba1()
        self.construir_aba2()
        self.construir_aba3()
        self.construir_aba4()

        # Botões de Salvar/Cancelar
        frame_botoes = tk.Frame(frame_bg, bg=self.branca_pura)
        frame_botoes.grid(row=2, column=0, sticky='e', padx=20, pady=15)

        self.btn_cancelar = tk.Button(
            frame_botoes, text='Cancelar', font=("Segoe UI", 11, "bold"),
            bg=self.branca_pura, fg="#dc3545", bd=1, relief="solid",
            cursor="hand2", command=self.janela.destroy
        )
        self.btn_cancelar.grid(row=0, column=0, padx=10, ipadx=15, ipady=3)

        self.btn_salvar = tk.Button(
            frame_botoes, text='Salvar Cadastro ✔', font=("Segoe UI", 11, "bold"),
            bg="#198754", fg="white", bd=0, cursor="hand2",
            command=self.salvar_cliente
        )
        self.btn_salvar.grid(row=0, column=1, ipadx=15, ipady=4)

    # ==========================================
    # ABA 1 - DADOS PRINCIPAIS
    # ==========================================
    def construir_aba1(self):
        for i in range(4):
            self.aba1.columnconfigure(i, weight=1)

        # Linha 0 e 1
        tk.Label(self.aba1, text='Razão Social:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=0, column=0, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_razao, font=self.fonte_normal).grid(
            row=1, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='CNPJ / CPF:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=0, column=1, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_cnpj_cpf, font=self.fonte_normal).grid(
            row=1, column=1, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Mercado:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=0, column=2, sticky='w', padx=5, pady=(10, 2))
        ttk.Combobox(self.aba1, textvariable=self.v_mercado, values=['Contábil', 'Corporativo'],
                     font=self.fonte_normal).grid(row=1, column=2, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Tipo de Nuvem:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=0, column=3, sticky='w', padx=5, pady=(10, 2))
        ttk.Combobox(self.aba1, textvariable=self.v_tipo_nuvem, values=['Compartilhada', 'Híbrido'],
                     font=self.fonte_normal).grid(row=1, column=3, sticky='ew', padx=5, ipady=3)

        # Linha 2 e 3
        tk.Label(self.aba1, text='POD:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=2, column=0, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_pod, font=self.fonte_normal).grid(
            row=3, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Razão Social Antiga:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=2, column=1, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_razao_antiga, font=self.fonte_normal).grid(
            row=3, column=1, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Código AG:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=2, column=2, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_cod_ag, font=self.fonte_normal).grid(
            row=3, column=2, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Pasta de Rede:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=2, column=3, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_pasta_de_rede, font=self.fonte_normal).grid(
            row=3, column=3, sticky='ew', padx=5, ipady=3)

        # Linha 4 e 5
        tk.Label(self.aba1, text='Contato:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=4, column=0, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_contato, font=self.fonte_normal).grid(
            row=5, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Qnt. Usuários:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=4, column=1, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_qnt_usuarios, font=self.fonte_normal).grid(
            row=5, column=1, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Origem:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=4, column=2, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_origem, font=self.fonte_normal).grid(
            row=5, column=2, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Telefone/Celular:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=4, column=3, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_telefone, font=self.fonte_normal).grid(
            row=5, column=3, sticky='ew', padx=5, ipady=3)

        # Linha 6 e 7
        tk.Label(self.aba1, text='E-mail:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=6, column=0, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_email, font=self.fonte_normal).grid(
            row=7, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Sistemas:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=6, column=1, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_sistemas, font=self.fonte_normal).grid(
            row=7, column=1, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Status:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=6, column=2, sticky='w', padx=5, pady=(10, 2))
        ttk.Combobox(self.aba1, textvariable=self.v_status, values=['Ativo', 'Inativo', 'Cancelado'],
                     font=self.fonte_normal).grid(row=7, column=2, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Tipo de Banco:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=6, column=3, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_tipo_banco, font=self.fonte_normal).grid(
            row=7, column=3, sticky='ew', padx=5, ipady=3)

        # Linha 8 e 9
        tk.Label(self.aba1, text='Valor Seguro:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=8, column=0, sticky='w', padx=5, pady=(10, 2))
        tk.Entry(self.aba1, textvariable=self.v_valor_seguro, font=self.fonte_normal).grid(
            row=9, column=0, sticky='ew', padx=5, ipady=3)

    # ==========================================
    # ABA 2 - BANCOS DE DADOS
    # ==========================================
    def construir_aba2(self):
        self.aba2.rowconfigure(2, weight=1)
        self.aba2.columnconfigure(0, weight=1)

        frame_entrada_aba2 = tk.Frame(self.aba2, bg=self.branca_pura)
        frame_entrada_aba2.grid(row=0, column=0, sticky='ew', padx=10, pady=5)

        for i in range(3):
            frame_entrada_aba2.columnconfigure(i, weight=1)

        # Linha 0 e 1 (Inputs)
        tk.Label(frame_entrada_aba2, text='SGBD:',
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=0, column=0, sticky='w', padx=5, pady=(5, 2))
        ttk.Combobox(frame_entrada_aba2, textvariable=self.v_b_sgbd,values=['Firebird', 'MSSQL'],
                  font=self.fonte_normal).grid(row=1, column=0, sticky='ew', padx=5)

        tk.Label(frame_entrada_aba2, text='IP Servidor:',
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=0, column=1, sticky='w', padx=5, pady=(5, 2))
        ttk.Entry(frame_entrada_aba2, textvariable=self.v_b_ip_servidor,
                  font=self.fonte_normal).grid(row=1, column=1, sticky='ew', padx=5)

        tk.Label(frame_entrada_aba2, text='Nome do Banco:',
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=0, column=2, sticky='w', padx=5, pady=(5, 2))
        ttk.Entry(frame_entrada_aba2, textvariable=self.v_b_nome_banco,
                  font=self.fonte_normal).grid(row=1, column=2, sticky='ew', padx=5)

        # Linha 2 e 3
        tk.Label(frame_entrada_aba2, text='Caminho da Pasta do Banco:',
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=2, column=0, sticky='w', padx=5, pady=(10, 2))
        ttk.Entry(frame_entrada_aba2, textvariable=self.v_b_caminho_de_pasta_banco,
                  font=self.fonte_normal).grid(row=3, column=0, sticky='ew', padx=5)

        tk.Label(frame_entrada_aba2, text='Usuário (BD):',
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=2, column=1, sticky='w', padx=5, pady=(10, 2))
        ttk.Entry(frame_entrada_aba2, textvariable=self.v_b_usuario,
                  font=self.fonte_normal).grid(row=3, column=1, sticky='ew', padx=5)

        tk.Label(frame_entrada_aba2, text='Senha (BD):',
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=2, column=2, sticky='w', padx=5, pady=(10, 2))
        ttk.Entry(frame_entrada_aba2, textvariable=self.v_b_senha,
                  font=self.fonte_normal).grid(row=3, column=2, sticky='ew', padx=5)

        # Botão Adicionar Banco
        frame_btn = tk.Frame(self.aba2, bg=self.branca_pura)
        frame_btn.grid(row=1, column=0, sticky='ew', padx=10, pady=5)
        self.btn_add_banco = tk.Button(
            frame_btn, text='+ Adicionar Banco',
            bg="#0d6efd", fg="white", bd=0,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
            command=self.adicionar_banco
        )
        self.btn_add_banco.pack(side='right', padx=5, ipadx=10, ipady=3)

        # Tabela (6 colunas correspondentes aos 6 campos)
        colunas = ('SGBD', 'IP Server', 'Nome Banco', 'Caminho B.', 'Usuário', 'Senha')
        larguras = [100, 120, 130, 220, 100, 100]

        self.tabela_bancos = ttk.Treeview(self.aba2, columns=colunas, show='headings', selectmode='browse')
        self.tabela_bancos.grid(row=2, column=0, sticky='nsew', padx=10, pady=5)

        for i, col in enumerate(colunas):
            self.tabela_bancos.heading(col, text=col)
            self.tabela_bancos.column(col, width=larguras[i], anchor='center')

        scroll = ttk.Scrollbar(self.aba2, orient='vertical', command=self.tabela_bancos.yview)
        self.tabela_bancos.configure(yscrollcommand=scroll.set)
        scroll.grid(row=2, column=1, sticky='ns', pady=5)

        self.btn_del_banco = tk.Button(
            self.aba2, text='- Remover Banco Selecionado',
            bg="#dc3545", fg="white", bd=0,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
            command=self.remover_banco
        )
        self.btn_del_banco.grid(row=3, column=0, sticky='w', padx=10, pady=(0, 10), ipadx=10, ipady=3)

    def adicionar_banco(self):
        dados_de_insercao_banco = (
            self.v_b_sgbd.get().strip(),
            self.v_b_ip_servidor.get().strip(),
            self.v_b_nome_banco.get().strip(),
            self.v_b_caminho_de_pasta_banco.get().strip(),
            self.v_b_usuario.get().strip(),
            self.v_b_senha.get().strip()
        )

        if not dados_de_insercao_banco[0]:
            messagebox.showwarning('Aviso', 'O campo SGBD é obrigatório.', parent=self.janela)
            return
        if not dados_de_insercao_banco[1]:
            messagebox.showwarning('Aviso', 'O campo IP Servidor é obrigatório.', parent=self.janela)
            return
        if not dados_de_insercao_banco[2]:
            messagebox.showwarning('Aviso', 'O campo Nome do Banco é obrigatório.', parent=self.janela)
            return
        if not dados_de_insercao_banco[3]:
            messagebox.showwarning('Aviso', 'O campo Caminho da Pasta do Banco é obrigatório.', parent=self.janela)
            return
        if not dados_de_insercao_banco[4]:
            messagebox.showwarning('Aviso', 'O campo Usuário (BD) é obrigatório.', parent=self.janela)
            return
        if not dados_de_insercao_banco[5]:
            messagebox.showwarning('Aviso', 'O campo Senha (BD) é obrigatório.', parent=self.janela)
            return

        self.tabela_bancos.insert('', 'end', values=dados_de_insercao_banco)

        for var in [
            self.v_b_sgbd,
            self.v_b_ip_servidor,
            self.v_b_nome_banco,
            self.v_b_caminho_de_pasta_banco,
            self.v_b_usuario,
            self.v_b_senha
        ]:
            var.set('')

    def remover_banco(self):
        banco_selecionado = self.tabela_bancos.selection()
        if banco_selecionado:
            self.tabela_bancos.delete(banco_selecionado)
        else:
            messagebox.showwarning('Aviso', 'Selecione um banco para remover.', parent=self.janela)

    # ==========================================
    # ABA 3 - USUÁRIOS (COM IMPORTAÇÃO .TXT)
    # ==========================================
    def construir_aba3(self):
        self.aba3.rowconfigure(2, weight=1)
        self.aba3.columnconfigure(0, weight=1)

        frame_in_usuarios_cliente = tk.Frame(self.aba3, bg=self.branca_pura)
        frame_in_usuarios_cliente.grid(row=0, column=0, sticky='ew', padx=10, pady=(15, 5))
        frame_in_usuarios_cliente.columnconfigure(1, weight=1)

        tk.Label(frame_in_usuarios_cliente, text='E-mail do Usuário:',
                 font=self.fonte_negrito, bg=self.branca_pura).grid(row=0, column=0, sticky='w', padx=5)
        ent_email_user = ttk.Entry(frame_in_usuarios_cliente, textvariable=self.v_usuarios_email, font=self.fonte_normal)
        ent_email_user.grid(row=0, column=1, sticky='ew', padx=5)
        # Permite pressionar Enter para adicionar mais rápido
        ent_email_user.bind('<Return>', lambda e: self.adicionar_usuario())

        # Barra de botões da Aba 3 (Adicionar, Importar TXT, Gerar Modelo TXT + Contador)
        frame_botao_add = tk.Frame(self.aba3, bg=self.branca_pura)
        frame_botao_add.grid(row=1, column=0, sticky='ew', padx=10, pady=5)

        self.lbl_total_usuarios = tk.Label(
            frame_botao_add,
            text='Total de Usuários: 0',
            font=('Segoe UI', 10, 'bold'),
            bg=self.branca_pura,
            fg='#198754'
        )
        self.lbl_total_usuarios.pack(side='left', padx=5)

        self.btn_add_user = tk.Button(
            frame_botao_add, text='+ Adicionar Usuário',
            bg="#0d6efd", fg="white", bd=0,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
            command=self.adicionar_usuario
        )
        self.btn_add_user.pack(side='right', padx=5, ipadx=10, ipady=3)

        self.btn_importar_txt = tk.Button(
            frame_botao_add, text='📂 Importar .TXT',
            bg="#198754", fg="white", bd=0,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
            command=self.importar_emails_txt
        )
        self.btn_importar_txt.pack(side='right', padx=5, ipadx=10, ipady=3)

        self.btn_modelo_txt = tk.Button(
            frame_botao_add, text='📄 Criar Modelo .TXT',
            bg="#6c757d", fg="white", bd=0,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
            command=self.gerar_modelo_txt
        )
        self.btn_modelo_txt.pack(side='right', padx=5, ipadx=10, ipady=3)

        # Tabela Usuários (Treeview)
        colunas = ('ID', 'E-mail')
        larguras = [30, 450]

        self.tabela_usuarios = ttk.Treeview(self.aba3, columns=colunas, show='headings', selectmode='browse')
        self.tabela_usuarios.grid(row=2, column=0, sticky='nsew', padx=10, pady=5)

        for i, col in enumerate(colunas):
            self.tabela_usuarios.heading(col, text=col)
            self.tabela_usuarios.column(col, width=larguras[i], anchor='center' if i == 0 else 'w')

        scroll = ttk.Scrollbar(self.aba3, orient='vertical', command=self.tabela_usuarios.yview)
        self.tabela_usuarios.configure(yscrollcommand=scroll.set)
        scroll.grid(row=2, column=1, sticky='ns', pady=5)

        self.btn_del_user = tk.Button(
            self.aba3, text='- Remover Usuário Selecionado',
            bg="#dc3545", fg="white", bd=0,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
            command=self.remover_usuario
        )
        self.btn_del_user.grid(row=3, column=0, sticky='w', padx=10, pady=(0, 10), ipadx=10, ipady=3)

    def atualizar_contagem_usuarios(self, sincronizar_aba1=True):
        """Renumera os IDs (1, 2, 3...) na tabela e atualiza o contador."""
        itens = self.tabela_usuarios.get_children()
        for indice, item_id in enumerate(itens, start=1):
            valores = self.tabela_usuarios.item(item_id)['values']
            email = valores[1] if len(valores) > 1 else ""
            self.tabela_usuarios.item(item_id, values=(indice, email))

        total = len(itens)
        self.lbl_total_usuarios.config(text=f'Total de Usuários: {total}')
        if sincronizar_aba1:
            self.v_qnt_usuarios.set(str(total))

    def adicionar_usuario(self):
        email = self.v_usuarios_email.get().strip()
        if not email:
            messagebox.showwarning('Aviso', 'Preencha o E-mail do Usuário.', parent=self.janela)
            return

        proximo_id = len(self.tabela_usuarios.get_children()) + 1
        self.tabela_usuarios.insert('', 'end', values=(proximo_id, email))
        self.v_usuarios_email.set('')
        self.atualizar_contagem_usuarios()

    def remover_usuario(self):
        usuario_selecionado = self.tabela_usuarios.selection()
        if usuario_selecionado:
            self.tabela_usuarios.delete(usuario_selecionado)
            self.atualizar_contagem_usuarios()
        else:
            messagebox.showwarning('Aviso', 'Selecione um usuário para remover.', parent=self.janela)

    def gerar_modelo_txt(self):
        """Cria um arquivo .txt modelo para o operador preencher os e-mails."""
        caminho = filedialog.asksaveasfilename(
            parent=self.janela,
            title='Salvar Modelo de Importação de E-mails',
            defaultextension='.txt',
            initialfile='modelo_usuarios_emails.txt',
            filetypes=[('Arquivos de Texto', '*.txt')]
        )
        if not caminho:
            return

        conteudo_modelo = (
            "# MODELO DE IMPORTAÇÃO DE E-MAILS - PROTON\n"
            "# Insira um e-mail por linha. Linhas começando com # ou vazias serão ignoradas.\n"
            "usuario1@empresa.com.br\n"
            "usuario2@empresa.com.br\n"
            "usuario3@empresa.com.br\n"
        )
        try:
            with open(caminho, 'w', encoding='utf-8') as arquivo:
                arquivo.write(conteudo_modelo)
            messagebox.showinfo('Sucesso', f'Arquivo modelo salvo com sucesso em:\n{caminho}', parent=self.janela)
        except Exception as e:
            messagebox.showerror('Erro', f'Não foi possível criar o arquivo modelo:\n{e}', parent=self.janela)

    def importar_emails_txt(self):
        """Lê um arquivo .txt e insere todos os e-mails enumerados na tabela."""
        caminho = filedialog.askopenfilename(
            parent=self.janela,
            title='Selecionar Arquivo .TXT com E-mails',
            filetypes=[('Arquivos de Texto', '*.txt'), ('Todos os Arquivos', '*.*')]
        )
        if not caminho:
            return

        try:
            with open(caminho, 'r', encoding='utf-8') as arquivo:
                linhas = arquivo.readlines()

            adicionados = 0
            for linha in linhas:
                email = linha.strip()
                # Ignora linhas vazias ou comentários iniciados com #
                if not email or email.startswith('#'):
                    continue
                proximo_id = len(self.tabela_usuarios.get_children()) + 1
                self.tabela_usuarios.insert('', 'end', values=(proximo_id, email))
                adicionados += 1

            self.atualizar_contagem_usuarios()
            messagebox.showinfo('Importação Concluída', f'{adicionados} e-mail(s) importado(s) com sucesso!', parent=self.janela)
        except Exception as e:
            messagebox.showerror('Erro', f'Erro ao importar o arquivo:\n{e}', parent=self.janela)

    # ==========================================
    # ABA 4 - WEBSERVICES
    # ==========================================
    def construir_aba4(self):
        self.aba4.rowconfigure(2, weight=1)
        self.aba4.columnconfigure(0, weight=1)

        frame_integracao_webservices = tk.Frame(self.aba4, bg=self.branca_pura)
        frame_integracao_webservices.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        for i in range(4):
            frame_integracao_webservices.columnconfigure(i, weight=1)

        # Linhas 0 e 1
        tk.Label(frame_integracao_webservices, text="Integração (Nome):", font=self.fonte_negrito, bg=self.branca_pura).grid(row=0, column=0, sticky='w', padx=5)
        ttk.Entry(frame_integracao_webservices, textvariable=self.v_w_int, font=self.fonte_normal).grid(row=1, column=0, sticky='ew', padx=5)

        tk.Label(frame_integracao_webservices, text="Servidor (IP/Host):", font=self.fonte_negrito, bg=self.branca_pura).grid(row=0, column=1, sticky='w', padx=5)
        ttk.Entry(frame_integracao_webservices, textvariable=self.v_w_serv, font=self.fonte_normal).grid(row=1, column=1, sticky='ew', padx=5)

        tk.Label(frame_integracao_webservices, text="Porta:", font=self.fonte_negrito, bg=self.branca_pura).grid(row=0, column=2, sticky='w', padx=5)
        ttk.Entry(frame_integracao_webservices, textvariable=self.v_w_porta, font=self.fonte_normal).grid(row=1, column=2, sticky='ew', padx=5)

        tk.Label(frame_integracao_webservices, text="Endereço SOAP:", font=self.fonte_negrito, bg=self.branca_pura).grid(row=0, column=3, sticky='w', padx=5)
        ttk.Entry(frame_integracao_webservices, textvariable=self.v_w_soap, font=self.fonte_normal).grid(row=1, column=3, sticky='ew', padx=5)

        # Linhas 2 e 3
        tk.Label(frame_integracao_webservices, text="Endereço WSDL:", font=self.fonte_negrito, bg=self.branca_pura).grid(row=2, column=0, sticky='w', padx=5, pady=(10, 0))
        ttk.Entry(frame_integracao_webservices, textvariable=self.v_w_wsdl, font=self.fonte_normal).grid(row=3, column=0, sticky='ew', padx=5)

        tk.Label(frame_integracao_webservices, text="String de Conexão:", font=self.fonte_negrito, bg=self.branca_pura).grid(row=2, column=1, sticky='w', padx=5, pady=(10, 0))
        ttk.Entry(frame_integracao_webservices, textvariable=self.v_w_str, font=self.fonte_normal).grid(row=3, column=1, sticky='ew', padx=5)

        tk.Label(frame_integracao_webservices, text="Usuário BD (WS):", font=self.fonte_negrito, bg=self.branca_pura).grid(row=2, column=2, sticky='w', padx=5, pady=(10, 0))
        ttk.Entry(frame_integracao_webservices, textvariable=self.v_w_usu, font=self.fonte_normal).grid(row=3, column=2, sticky='ew', padx=5)

        tk.Label(frame_integracao_webservices, text="Senha BD (WS):", font=self.fonte_negrito, bg=self.branca_pura).grid(row=2, column=3, sticky='w', padx=5, pady=(10, 0))
        ttk.Entry(frame_integracao_webservices, textvariable=self.v_w_senha, font=self.fonte_normal).grid(row=3, column=3, sticky='ew', padx=5)

        # Botão Adicionar WS
        frame_btn_add = tk.Frame(self.aba4, bg=self.branca_pura)
        frame_btn_add.grid(row=1, column=0, sticky='ew', padx=10)
        self.btn_add_ws = tk.Button(
            frame_btn_add, text='+ Adicionar WS na tabela',
            bg="#0d6efd", fg="white", bd=0,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
            command=self.adicionar_ws
        )
        self.btn_add_ws.pack(side='right', pady=5, ipadx=10, ipady=3)

        # Tabela (Treeview)
        colunas = ('Integração', 'Servidor', 'Porta', 'SOAP', 'WSDL', 'Conexão DB', 'Usuário DB', 'Senha DB')
        larguras = [100, 120, 60, 150, 150, 150, 80, 80]

        self.tabela_webservices = ttk.Treeview(self.aba4, columns=colunas, show='headings', selectmode='browse')
        self.tabela_webservices.grid(row=2, column=0, sticky='nsew', padx=10, pady=5)

        for i, col in enumerate(colunas):
            self.tabela_webservices.heading(col, text=col)
            self.tabela_webservices.column(col, width=larguras[i], anchor='center')

        scroll = ttk.Scrollbar(self.aba4, orient='vertical', command=self.tabela_webservices.yview)
        self.tabela_webservices.configure(yscrollcommand=scroll.set)
        scroll.grid(row=2, column=1, sticky='ns', pady=5)

        self.btn_del_ws = tk.Button(
            self.aba4, text='- Remover Integração Selecionada',
            bg="#dc3545", fg="white", bd=0,
            font=("Segoe UI", 9, "bold"), cursor="hand2",
            command=self.remover_ws
        )
        self.btn_del_ws.grid(row=3, column=0, sticky='w', padx=10, pady=(0, 10), ipadx=10, ipady=3)

    def sugerir_proxima_porta_ws(self):
        """Calcula a próxima porta livre considerando o banco e a tabela atual da tela."""
        from dao.cliente_compartilhado_dao import ClienteCompartilhadoDAO
        dao = ClienteCompartilhadoDAO()
        proxima_banco = dao.obter_proxima_porta_ws()

        portas_na_tela = []
        for item_id in self.tabela_webservices.get_children():
            valores = self.tabela_webservices.item(item_id)['values']
            if len(valores) >= 3 and str(valores[2]).strip().isdigit():
                portas_na_tela.append(int(str(valores[2]).strip()))

        if portas_na_tela:
            proxima = max(proxima_banco, max(portas_na_tela) + 1)
        else:
            proxima = proxima_banco

        self.v_w_porta.set(str(proxima))

    def adicionar_ws(self):
        v = (
            self.v_w_int.get().strip(), self.v_w_serv.get().strip(),
            self.v_w_porta.get().strip(), self.v_w_soap.get().strip(),
            self.v_w_wsdl.get().strip(), self.v_w_str.get().strip(),
            self.v_w_usu.get().strip(), self.v_w_senha.get().strip()
        )
        if not v[0]:
            messagebox.showwarning("Aviso", "Preencha a Integração para adicionar.", parent=self.janela)
            return
        if not v[2] or not v[2].isdigit():
            messagebox.showwarning("Aviso", "Informe um número válido para a Porta.", parent=self.janela)
            return

        # 1. Verifica duplicidade na própria tabela da tela
        for item_id in self.tabela_webservices.get_children():
            porta_existente = str(self.tabela_webservices.item(item_id)['values'][2]).strip()
            if porta_existente == v[2]:
                messagebox.showwarning("Porta Duplicada", f"A porta {v[2]} já foi adicionada nesta lista.", parent=self.janela)
                return

        # 2. Verifica duplicidade no banco de dados
        from dao.cliente_compartilhado_dao import ClienteCompartilhadoDAO
        if ClienteCompartilhadoDAO().porta_ws_em_uso(v[2], ignorar_cliente_id=self.cliente_id):
            messagebox.showwarning("Porta em Uso", f"A porta {v[2]} já está cadastrada em outro cliente no banco.", parent=self.janela)
            return

        self.tabela_webservices.insert('', 'end', values=v)
        for var in [
            self.v_w_int, self.v_w_serv, self.v_w_soap,
            self.v_w_wsdl, self.v_w_str, self.v_w_usu, self.v_w_senha
        ]:
            var.set("")

        # Já sugere a próxima porta automaticamente (+1)
        self.sugerir_proxima_porta_ws()

    def remover_ws(self):
        sel = self.tabela_webservices.selection()
        if sel:
            self.tabela_webservices.delete(sel)
            if not self.somente_leitura:
                self.sugerir_proxima_porta_ws()
        else:
            messagebox.showwarning("Aviso", "Selecione uma integração para remover.", parent=self.janela)

    # ==========================================
    # LÓGICA DE DADOS (Carga e Salvamento)
    # ==========================================
    def aplicar_somente_leitura(self):
        self.janela.title('Detalhes do Cliente Compartilhado (Modo: Leitura)')
        self.btn_salvar.grid_remove()
        self.btn_cancelar.config(text='Fechar')

        def desativar_tudo(widget):
            for child in widget.winfo_children():
                if isinstance(child, (ttk.Treeview, ttk.Scrollbar)):
                    continue
                if child == self.btn_cancelar:
                    continue
                try:
                    child.config(state='disabled')
                except tk.TclError:
                    pass
                desativar_tudo(child)

        desativar_tudo(self.aba1)
        desativar_tudo(self.aba2)
        desativar_tudo(self.aba3)
        desativar_tudo(self.aba4)

    def carregar_dados(self):
        from dao.cliente_compartilhado_dao import ClienteCompartilhadoDAO
        dao = ClienteCompartilhadoDAO()
        cliente = dao.buscar_por_id(self.cliente_id)

        if cliente:
            self.janela.title(f'Editar: {cliente.razao_social}')
            self.v_razao.set(cliente.razao_social)
            self.v_cnpj_cpf.set(cliente.cpf_cnpj)
            self.v_mercado.set(cliente.mercado)
            self.v_tipo_nuvem.set(cliente.tipo_nuvem)
            self.v_pod.set(cliente.pod)
            self.v_razao_antiga.set(cliente.razao_social_antigos)
            self.v_cod_ag.set(cliente.cod_ag)
            self.v_pasta_de_rede.set(cliente.pasta_rede)
            self.v_contato.set(cliente.contato)
            self.v_qnt_usuarios.set(cliente.qnt_usuarios)
            self.v_origem.set(cliente.origem)
            self.v_telefone.set(cliente.telefone)
            self.v_email.set(cliente.email)
            self.v_sistemas.set(cliente.sistemas)
            self.v_status.set(cliente.status)
            self.v_tipo_banco.set(cliente.tipo_de_banco)
            self.v_valor_seguro.set(cliente.valor_seguro)

            # Bancos: o DAO retorna 10 colunas; exibimos as 6 utilizadas na tabela
            # Índices: 0=sgbd, 2=ip_servidor, 3=nome_banco, 4=caminho_banco, 7=usuario_banco, 8=senha_banco
            for b in dao.buscar_bancos(self.cliente_id):
                self.tabela_bancos.insert('', 'end', values=(
                    b[0] or '', b[2] or '', b[3] or '', b[4] or '', b[7] or '', b[8] or ''
                ))

            # Usuários: o DAO retorna (nome_usuario, email_usuario, perfil); exibimos (ID, E-mail)
            for idx, u in enumerate(dao.buscar_usuarios(self.cliente_id), start=1):
                email_u = u[1] if u[1] else (u[0] or '')
                self.tabela_usuarios.insert('', 'end', values=(idx, email_u))
            self.atualizar_contagem_usuarios(sincronizar_aba1=False)

            # WebServices: o DAO retorna as 8 colunas na mesma ordem da tabela
            for w in dao.buscar_webservices(self.cliente_id):
                self.tabela_webservices.insert('', 'end', values=tuple(col or '' for col in w))

    def salvar_cliente(self):
        razao = self.v_razao.get().strip()
        cnpj_cpf = self.v_cnpj_cpf.get().strip()
        mercado = self.v_mercado.get().strip()
        tipo_nuvem = self.v_tipo_nuvem.get().strip()
        pod = self.v_pod.get().strip()
        cod_ag = self.v_cod_ag.get().strip()
        pasta_de_rede = self.v_pasta_de_rede.get().strip()
        contato = self.v_contato.get().strip()
        qnt_usuarios = self.v_qnt_usuarios.get().strip()
        origem = self.v_origem.get().strip()
        telefone = self.v_telefone.get().strip()
        email = self.v_email.get().strip()
        sistemas = self.v_sistemas.get().strip()
        status = self.v_status.get().strip()
        tipo_banco = self.v_tipo_banco.get().strip()

        validacoes = [
            (razao, 'Razão Social é obrigatória.'),
            (cnpj_cpf, 'Campo CNPJ/CPF é obrigatório.'),
            (mercado, 'O campo Mercado é obrigatório.'),
            (tipo_nuvem, 'Tipo de Nuvem é obrigatório.'),
            (pod, 'O campo "POD" é obrigatório.'),
            (cod_ag, 'Código AG é obrigatório.'),
            (pasta_de_rede, 'Campo Pasta de Rede é obrigatório.'),
            (contato, 'Campo Contato do cliente é obrigatório.'),
            (qnt_usuarios, 'Campo Quantidade de Usuários é obrigatório.'),
            (origem, 'Campo Origem do cliente é obrigatório.'),
            (telefone, 'Campo de Telefone é obrigatório.'),
            (email, 'Campo de E-mail é obrigatório.'),
            (sistemas, 'Campo de Sistemas é obrigatório.'),
            (status, 'Campo de Status é obrigatório.'),
            (tipo_banco, 'Campo de Tipo de Banco (Firebird ou MSSQL) é obrigatório.')
        ]

        for valor, mensagem in validacoes:
            if not valor:
                messagebox.showwarning('Aviso', mensagem, parent=self.janela)
                self.notebook.select(self.aba1)
                return

        from models.cliente_compartilhado import ClienteCompartilhado
        from models.banco_compartilhado import BancoCompartilhado
        from models.usuario_compartilhado import UsuarioCompartilhado
        from models.webservice_compartilhado import WebServiceCompartilhado
        from dao.cliente_compartilhado_dao import ClienteCompartilhadoDAO

        try:
            pod_val = int(pod or 0)
        except ValueError:
            pod_val = 0

        try:
            usu_val = int(qnt_usuarios or 0)
        except ValueError:
            usu_val = 0

        cliente = ClienteCompartilhado(
            id_cliente=self.cliente_id if self.cliente_id else 0,
            mercado=mercado,
            tipo_nuvem=tipo_nuvem,
            pod=pod_val,
            razao_social=razao,
            cpf_cnpj=cnpj_cpf,
            razao_social_antigos=self.v_razao_antiga.get().strip(),
            cod_ag=cod_ag,
            pasta_rede=pasta_de_rede,
            contato=contato,
            qnt_usuarios=usu_val,
            origem=origem,
            telefone=telefone,
            email=email,
            sistemas=sistemas,
            status=status,
            tipo_de_banco=tipo_banco,
            valor_seguro=self.v_valor_seguro.get().strip()
        )
        cliente.criado_por = self.usuario_logado


        # Monta lista de Bancos mapeando exatamente os 6 campos da tabela
        lst_bancos = []
        for item_id in self.tabela_bancos.get_children():
            vals = self.tabela_bancos.item(item_id)['values']
            lst_bancos.append(BancoCompartilhado(
                sgbd=str(vals[0]),
                ip_servidor=str(vals[1]),
                nome_banco=str(vals[2]),
                caminho_banco=str(vals[3]),
                usuario_banco=str(vals[4]),
                senha_banco=str(vals[5])
            ))

        # Monta lista de Usuários pegando apenas o E-mail (índice 1)
        lst_users = []
        for item_id in self.tabela_usuarios.get_children():
            vals = self.tabela_usuarios.item(item_id)['values']
            lst_users.append(UsuarioCompartilhado(
                nome_usuario="",
                email_usuario=str(vals[1]),
                perfil=""
            ))

        # Monta lista de WebServices
        lst_ws = []
        for item_id in self.tabela_webservices.get_children():
            vals = self.tabela_webservices.item(item_id)['values']
            lst_ws.append(WebServiceCompartilhado(
                integracao=str(vals[0]),
                servidor_ws=str(vals[1]),
                porta=str(vals[2]),
                endereco_soap=str(vals[3]),
                endereco_wsdl=str(vals[4]),
                string_conexao_bd=str(vals[5]),
                usuario_bd=str(vals[6]),
                senha_bd=str(vals[7])
            ))

        try:
            dao = ClienteCompartilhadoDAO()
            dao.salvar_completo(cliente, lst_bancos, lst_users, lst_ws)
            messagebox.showinfo("Sucesso", "Cliente guardado com sucesso!", parent=self.janela)
            
            acao_log = "EDICAO_COMPARTILHADO" if self.cliente_id else "CADASTRO_COMPARTILHADO"
            LoggerAuditoria.registrar(self.usuario_logado, acao_log, f"Cliente compartilhado '{razao}'")
            
            if self.tabela_atualizacao:
                self.tabela_atualizacao()
            self.janela.destroy()
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro ao salvar:\n{e}", parent=self.janela)

    # ==========================================
    # MENU DE CONTEXTO (COPIAR E COLAR)
    # ==========================================
    def configurar_menu_contexto(self):
        self.menu_contexto = tk.Menu(self.janela, tearoff=0)
        self.menu_contexto.add_command(label='Recortar', command=self.recortar_texto)
        self.menu_contexto.add_command(label='Copiar', command=self.copiar_texto)
        self.menu_contexto.add_command(label='Colar', command=self.colar_texto)
        self.janela.bind_class("TEntry", "<Button-3>", self.mostrar_menu_contexto)
        self.janela.bind_class("Entry", "<Button-3>", self.mostrar_menu_contexto)
        self.janela.bind_class("TCombobox", "<Button-3>", self.mostrar_menu_contexto)

    def mostrar_menu_contexto(self, event):
        self.widget_atual = event.widget
        self.widget_atual.focus()
        self.menu_contexto.tk_popup(event.x_root, event.y_root)

    def copiar_texto(self):
        try:
            texto = self.widget_atual.selection_get()
            self.janela.clipboard_clear()
            self.janela.clipboard_append(texto)
        except tk.TclError:
            pass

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