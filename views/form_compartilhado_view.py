import tkinter as tk
from tkinter import ttk, messagebox
import re

class FormCompartilhadoView:
    def __init__(self, root: tk.Tk, tabela_atualizacao = None, cliente_id= None, somente_leitura = None):
        self.root = root
        self.tabela_atualizacao = tabela_atualizacao
        self.cliente_id = cliente_id
        self.somente_leitura = somente_leitura

        self.janela = tk.Toplevel(self.root)
        self.janela.title('Cadastro Cliente Compartilhado')
        self.janela.geometry('1100x750')
        self.janela.configure(bg='#e9ecef')
        self.janela.grab_set()
        self.janela.focus_force()

        self.janela.update_idletasks()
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
        self.v_nuvem = tk.StringVar()
        self.v_pod = tk.StringVar()
        self.v_razao_antiga = tk.StringVar()
        self.v_cod_ag = tk.StringVar()
        self.v_pasta_de_rede = tk.StringVar()
        self.v_contato = tk.StringVar()
        self.v_qnt_usuarios = tk.StringVar()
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
        self.v_u_email = tk.StringVar()
        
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

    def construir_interface(self):
        self.janela.rowconfigure(0, weight=1)
        self.janela.columnconfigure(0, weight=1)

        frame_bg = tk.Frame(self.janela, bg=self.branca_pura, bd=1, relief='solid')
        frame_bg.grid(row=0, column=0, sticky='nsew', padx=15, pady=15)
        frame_bg.columnconfigure(0, weight=1)
        frame_bg.rowconfigure(1, weight=1)

        tk.Label(frame_bg, text='Gestão de Clientes - Nuvem Compartilhada', 
                 font='Segoe UI 18 bold', bg=self.branca_pura, fg="#212529").grid(
                     row=0, column=0, sticky='w', padx=20, pady=15
                 )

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

        self.btn_cancelar = tk.Button(frame_botoes, text='Cancelar', font=("Segoe UI", 11, "bold"), bg=self.branca_pura, fg="#dc3545", bd=1, relief="solid", cursor="hand2", command=self.janela.destroy)
        self.btn_cancelar.grid(row=0, column=0, padx=10, ipadx=15, ipady=3)
        
        self.btn_salvar = tk.Button(frame_botoes, text='Salvar Cadastro ✔', font=("Segoe UI", 11, "bold"), bg="#198754", fg="white", bd=0, cursor="hand2", command=self.salvar_cliente)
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
                        row=0, column=0, sticky='w', padx=5, pady=(10,2))

        tk.Entry(self.aba1, textvariable=self.v_razao, font=self.fonte_normal).grid(
            row=1, column=0, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='CNPJ / CPF:', font=self.fonte_negrito,
                    bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                        row=0, column=1, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_cnpj_cpf, font=self.fonte_normal).grid(
                    row=1, column=1, sticky='ew', padx=5, ipady=3)


        tk.Label(self.aba1, text='Mercado:', font=self.fonte_negrito,
                    bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                        row=0, column=2, sticky='w', padx=5, pady=(10,2))

        ttk.Combobox(self.aba1, textvariable=self.v_mercado, values=['Contábil', 'Corporativo'], font=self.fonte_normal).grid(
                        row=1, column=2, sticky='ew', padx=5, ipady=3)

        tk.Label(self.aba1, text='Tipo de Nuvem:', font=self.fonte_negrito,
                            bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                                row=0, column=3, sticky='w', padx=5, pady=(10,2))
        
        ttk.Combobox(self.aba1, textvariable=self.v_nuvem, values=['Compartilhada', 'Híbrido'], font=self.fonte_normal).grid(
                        row=1, column=3, sticky='ew', padx=5, ipady=3)
        
        # Linha 2 e 3
        tk.Label(self.aba1, text='POD:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=2, column=0, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_pod, font=self.fonte_normal).grid(
                    row=3, column=0, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Razão Social Antiga:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=2, column=1, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_razao_antiga, font=self.fonte_normal).grid(
                    row=3, column=1, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Codigo AG:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=2, column=2, sticky='w', padx=5, pady=(10,2))

        tk.Entry(self.aba1, textvariable=self.v_cod_ag, font=self.fonte_normal).grid(
                    row=3, column=2, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Pasta de Rede:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=2, column=3, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_pasta_de_rede, font=self.fonte_normal).grid(
                    row=3, column=3, sticky='ew', padx=5, ipady=3)

        # Linha 4 e 5
        tk.Label(self.aba1, text='Contato:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=4, column=0, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_contato, font=self.fonte_normal).grid(
                    row=5, column=0, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Qnt. Usuarios:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=4, column=1, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_qnt_usuarios, font=self.fonte_normal).grid(
                    row=5, column=1, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Origem:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=4, column=2, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_origem, font=self.fonte_normal).grid(
                    row=5, column=2, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Telefone/Celular:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=4, column=3, sticky='w', padx=5, pady=(10,2))

        tk.Entry(self.aba1, textvariable=self.v_telefone, font=self.fonte_normal).grid(
                    row=5, column=3, sticky='ew', padx=5, ipady=3)

        # Linha 6 e 7
        tk.Label(self.aba1, text='E-mail:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=6, column=0, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_email, font=self.fonte_normal).grid(
                    row=7, column=0, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Sistemas:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=6, column=1, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_sistemas, font=self.fonte_normal).grid(
                    row=7, column=1, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Status:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=6, column=2, sticky='w', padx=5, pady=(10,2))
        
        ttk.Combobox(self.aba1, textvariable=self.v_status, values=['Ativo', 'Inativo', 'Cancelado'],font=self.fonte_normal).grid(
                    row=7, column=2, sticky='ew', padx=5, ipady=3)
        
        tk.Label(self.aba1, text='Tipo de Banco:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=6, column=3, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_tipo_banco, font=self.fonte_normal).grid(
                    row=7, column=3, sticky='ew', padx=5, ipady=3)
        
        # Linha 8 e 9
        tk.Label(self.aba1, text='Valor Seguro:', font=self.fonte_negrito,
                 bg=self.branca_pura, fg=self.cinza_azulado_escuro).grid(
                     row=8, column=0, sticky='w', padx=5, pady=(10,2))
        
        tk.Entry(self.aba1, textvariable=self.v_valor_seguro, font=self.fonte_normal).grid(
                    row=9, column=0, sticky='ew', padx=5, ipady=3)

    # ==========================================
    # ABA 2 - BANCOS DE DADOS
    # ==========================================
    def construir_aba2(self):
        self.aba2.rowconfigure(5, weight=1)
        self.aba2.columnconfigure(0, weight=1)

        frame_entrada_aba2 = tk.Frame(self.aba2, bg=self.branca_pura)
        frame_entrada_aba2.grid(row=0, column=0, sticky='ew', padx=10, pady=5)

        for i in range(4):
            frame_entrada_aba2.columnconfigure(i, weight=1)

        # Linha 0 e 1 (Inputs)
        tk.Label(frame_entrada_aba2, text='SGBD:', 
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=0, column=0, sticky='w', padx=5)

        ttk.Entry(frame_entrada_aba2, 
                  textvariable=self.v_b_sgbd, font=self.fonte_normal).grid(
                      row=1, column=0, sticky='ew', padx=5)
        
        
        tk.Label(frame_entrada_aba2, text='IP Servidor:', 
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=0, column=1, sticky='w', padx=5)

        ttk.Entry(frame_entrada_aba2, 
                  textvariable=self.v_b_ip_servidorp, font=self.fonte_normal).grid(
                      row=1, column=1, sticky='ew', padx=5)
        
        tk.Label(frame_entrada_aba2, text='Nome do Banco:', 
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=0, column=2, sticky='w', padx=5)

        ttk.Entry(frame_entrada_aba2, 
                  textvariable=self.v_b_nome_banco, font=self.fonte_normal).grid(
                      row=1, column=2, sticky='ew', padx=5)

        # Linha 2 e 3

        tk.Label(frame_entrada_aba2, text='Caminho da Pasta do Banco:', 
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=2, column=0, sticky='w', padx=5)

        ttk.Entry(frame_entrada_aba2, 
                  textvariable=self.v_b_caminho_de_pasta_banco, font=self.fonte_normal).grid(
                      row=3, column=0, sticky='ew', padx=5)
        
        
        tk.Label(frame_entrada_aba2, text='Usuario (BD):', 
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=2, column=1, sticky='w', padx=5)

        ttk.Entry(frame_entrada_aba2, 
                  textvariable=self.v_b_usuario, font=self.fonte_normal).grid(
                      row=3, column=1, sticky='ew', padx=5)
        
        tk.Label(frame_entrada_aba2, text='Senha (BD):', 
                 font=self.fonte_negrito, bg=self.branca_pura).grid(
                     row=2, column=2, sticky='w', padx=5)

        ttk.Entry(frame_entrada_aba2, 
                  textvariable=self.v_b_senha, font=self.fonte_normal).grid(
                      row=3, column=2, sticky='ew', padx=5)

        # Botão Adicionar Banco
        frame_btn = tk.Frame(self.aba2, bg=self.branca_pura)
        frame_btn.grid(row=1, column=0, sticky='ew', padx=10)
        self.btn_add_banco = tk.Button(frame_btn, text='+ Adicionar Banco', 
                                       bg="#0d6efd", fg="white", bd=0, 
                                       font=("Segoe UI", 9, "bold"), cursor="hand2", command=self.adicionar_banco)
        self.btn_add_banco.grid(row=1, column=1, sticky='e', padx=5, ipadx=10, ipady=3)

        # Tabela
        colunas = ('SGBD', 'Segmento', 'IP Server', 'Nome Banco', 'Caminho B.', 'Usuário', 'Senha')
        larguras = [80, 80, 100, 80, 150, 80, 80]

        self.tabela_bancos = ttk.Treeview(self.aba2, columns=colunas, show='headings', selectmode='browse')
        self.tabela_bancos.grid(row=5, column=0, sticky='nsew', padx=10, pady=5)

        for i, col in enumerate(colunas):
            self.tabela_bancos.heading(col, text=col)
            self.tabela_bancos.column(col, width=larguras, anchor='center')

        scroll = ttk.Scrollbar(self.aba2, orient='vertical', command=self.tabela_bancos.yview)
        self.tabela_bancos.configure(yscrollcommand=scroll.set)
        scroll.grid(row=5, column=1, sticky='ns', pady=5)

        self.btn_del_banco = tk.Button(self.aba2, text='- Remover Banco Selecionado', 
                                       bg="#dc3545", fg="white", bd=0, 
                                       font=("Segoe UI", 9, "bold"), cursor="hand2", 
                                       command=self.remover_banco)
        self.btn_del_banco.grid(row=6, column=0, sticky='w', padx=10, 
                                pady=(0,10), ipadx=10, ipady=3)

    def adicionar_banco(self):
        dados_de_insercao_banco = (
                self.v_b_sgbd.get(),
                self.v_b_ip_servidor.get(),
                self.v_b_nome_banco.get(),
                self.v_b_caminho_de_pasta_banco.get(),
                self.v_b_usuario.get(),
                self.v_b_senha.get()
            )

        if not dados_de_insercao_banco[0]:
            messagebox.showwarning('Aviso', 'O campo SGBD é Obrigatorio')
            return
        
        if not dados_de_insercao_banco[1]:
            messagebox.showwarning('Aviso', 'O campo IP Servidor é Obrigatorio')
            return
        
        if not dados_de_insercao_banco[2]:
            messagebox.showwarning('Aviso', 'O campo Caminho da pasta é Obrigatorio')
            return
        
        if not dados_de_insercao_banco[3]:
            messagebox.showwarning('Aviso', 'O campo Usuário é Obrigatorio')
            return
        
        if not dados_de_insercao_banco[4]:
            messagebox.showwarning('Aviso', 'O campo Senha é Obrigatorio')
            return

        self.tabela_bancos.insert('', 'end', values=dados_de_insercao_banco)

        # Limpar os campos
        for var in [self.v_b_sgbd,
                        self.v_b_ip_servidor,
                        self.v_b_nome_banco,
                        self.v_b_caminho_de_pasta_banco,
                        self.v_b_usuario,
                        self.v_b_senha]:
            var.set('')

    def remover_banco(self):
        banco_selecionado = self.tabela_bancos.selection()
        if banco_selecionado: self.tabela_bancos(banco_selecionado)


    # ==========================================
    # ABA 3 - USUÁRIOS
    # ==========================================
    def construir_aba3(self):
        self.aba3.rowconfigure(3, weight=1)
        self.aba3.columnconfigure(0, weight=1)

        frame_in_usuarios_cliente = tk.Frame(self.aba3, bg=self.branca_pura)
        frame_in_usuarios_cliente.grid(row=0, column=0, sticky='ew', padx=10, pady=15)

        for i in range(3):
            frame_in_usuarios_cliente.columnconfigure(i, weight=1)
