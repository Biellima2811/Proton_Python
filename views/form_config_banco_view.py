import tkinter as tk
from tkinter import ttk, messagebox
from util.database import DatabaseConnection


class FormConfigBancoView:
    def __init__(self, root: tk.Tk):
        self.root = root

        self.janela = tk.Toplevel(self.root)
        self.janela.title('Configurar Conexão com Banco de Dados')
        self.janela.geometry('480x440')
        self.janela.configure(bg='#e9ecef')
        self.janela.resizable(False, False)
        self.janela.grab_set()
        self.janela.focus_force()

        self.janela.update_idletasks()
        x = (self.janela.winfo_screenwidth() // 2) - (480 // 2)
        y = (self.janela.winfo_screenheight() // 2) - (440 // 2)
        self.janela.geometry(f'+{x}+{y}')

        self.fonte_normal = ('Segoe UI', 10)
        self.fonte_negrito = ('Segoe UI', 9, 'bold')
        self.branco = '#ffffff'
        self.cinza_escuro = '#495057'

        atuais = DatabaseConnection.carregar_parametros()

        self.v_ip = tk.StringVar(value=atuais['ip_servidor'])
        self.v_porta = tk.StringVar(value=atuais['porta_db'])
        self.v_banco = tk.StringVar(value=atuais['nome_banco'])
        self.v_usuario = tk.StringVar(value=atuais['usuario_db'])
        self.v_senha = tk.StringVar(value=atuais['senha_db'])
        self.v_mostrar_senha = tk.BooleanVar(value=False)

        self.construir_interface()

    def construir_interface(self):
        self.janela.rowconfigure(0, weight=1)
        self.janela.columnconfigure(0, weight=1)

        frame_bg = tk.Frame(self.janela, bg=self.branco, bd=1, relief='solid')
        frame_bg.grid(row=0, column=0, sticky='nsew', padx=15, pady=15)
        frame_bg.columnconfigure(0, weight=3)
        frame_bg.columnconfigure(1, weight=1)

        tk.Label(
            frame_bg,
            text='⚙ Servidor PostgreSQL',
            font=('Segoe UI', 14, 'bold'),
            bg=self.branco,
            fg='#212529'
        ).grid(row=0, column=0, columnspan=2, sticky='w', padx=20, pady=(15, 4))

        tk.Label(
            frame_bg,
            text='Informe o endereço e credenciais do banco de dados Proton:',
            font=('Segoe UI', 9),
            bg=self.branco,
            fg='#6c757d'
        ).grid(row=1, column=0, columnspan=2, sticky='w', padx=20, pady=(0, 12))

        # Linha 1: Host / IP | Porta
        tk.Label(
            frame_bg, text='IP / Host do Servidor:',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=2, column=0, sticky='w', padx=(20, 8), pady=(4, 2))
        ttk.Entry(frame_bg, textvariable=self.v_ip, font=self.fonte_normal).grid(
            row=3, column=0, sticky='ew', padx=(20, 8), ipady=3
        )

        tk.Label(
            frame_bg, text='Porta:',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=2, column=1, sticky='w', padx=(8, 20), pady=(4, 2))
        ttk.Entry(frame_bg, textvariable=self.v_porta, font=self.fonte_normal).grid(
            row=3, column=1, sticky='ew', padx=(8, 20), ipady=3
        )

        # Linha 2: Nome do Banco | Usuário DB
        tk.Label(
            frame_bg, text='Nome do Banco (Database):',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=4, column=0, columnspan=2, sticky='w', padx=20, pady=(10, 2))
        ttk.Entry(frame_bg, textvariable=self.v_banco, font=self.fonte_normal).grid(
            row=5, column=0, columnspan=2, sticky='ew', padx=20, ipady=3
        )

        tk.Label(
            frame_bg, text='Usuário do Banco:',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=6, column=0, columnspan=2, sticky='w', padx=20, pady=(10, 2))
        ttk.Entry(frame_bg, textvariable=self.v_usuario, font=self.fonte_normal).grid(
            row=7, column=0, columnspan=2, sticky='ew', padx=20, ipady=3
        )

        # Linha 3: Senha do Banco + Mostrar senha
        tk.Label(
            frame_bg, text='Senha do Banco:',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=8, column=0, sticky='w', padx=20, pady=(10, 2))

        self.ent_senha = ttk.Entry(frame_bg, textvariable=self.v_senha, font=self.fonte_normal, show='*')
        self.ent_senha.grid(row=9, column=0, columnspan=2, sticky='ew', padx=20, ipady=3)

        tk.Checkbutton(
            frame_bg,
            text='Mostrar senha',
            variable=self.v_mostrar_senha,
            bg=self.branco,
            fg=self.cinza_escuro,
            activebackground=self.branco,
            command=self._alternar_senha
        ).grid(row=10, column=0, columnspan=2, sticky='w', padx=18, pady=(4, 8))

        frame_bg.rowconfigure(11, weight=1)

        # Rodapé de Botões
        frame_botoes = tk.Frame(frame_bg, bg=self.branco)
        frame_botoes.grid(row=12, column=0, columnspan=2, sticky='ew', padx=20, pady=(5, 15))

        tk.Button(
            frame_botoes,
            text='🔌 Testar Conexão',
            font=('Segoe UI', 9, 'bold'),
            bg='#0dcaf0',
            fg='#000000',
            bd=0,
            cursor='hand2',
            command=self.acao_testar
        ).pack(side='left', ipadx=10, ipady=5)

        tk.Button(
            frame_botoes,
            text='Salvar ✔',
            font=('Segoe UI', 10, 'bold'),
            bg='#198754',
            fg='white',
            bd=0,
            cursor='hand2',
            command=self.acao_salvar
        ).pack(side='right', ipadx=14, ipady=4)

        tk.Button(
            frame_botoes,
            text='Cancelar',
            font=('Segoe UI', 10, 'bold'),
            bg=self.branco,
            fg='#dc3545',
            bd=1,
            relief='solid',
            cursor='hand2',
            command=self.janela.destroy
        ).pack(side='right', padx=(0, 8), ipadx=10, ipady=3)

    def _alternar_senha(self):
        self.ent_senha.config(show='' if self.v_mostrar_senha.get() else '*')

    def _validar_campos(self):
        ip = self.v_ip.get().strip()
        porta = self.v_porta.get().strip()
        banco = self.v_banco.get().strip()
        usuario = self.v_usuario.get().strip()

        if not ip or not banco or not usuario:
            messagebox.showwarning('Aviso', 'Preencha IP/Host, Nome do Banco e Usuário.', parent=self.janela)
            return False
        if not porta.isdigit():
            messagebox.showwarning('Aviso', 'A Porta deve conter apenas números (ex: 5432).', parent=self.janela)
            return False
        return True

    def acao_testar(self):
        if not self._validar_campos():
            return

        ok, msg = DatabaseConnection.testar_conexao(
            self.v_ip.get(),
            self.v_porta.get(),
            self.v_banco.get(),
            self.v_usuario.get(),
            self.v_senha.get()
        )
        if ok:
            messagebox.showinfo('Conexão OK', msg, parent=self.janela)
        else:
            messagebox.showerror('Falha na Conexão', msg, parent=self.janela)

    def acao_salvar(self):
        if not self._validar_campos():
            return

        try:
            DatabaseConnection.salvar_parametros(
                self.v_ip.get(),
                self.v_porta.get(),
                self.v_banco.get(),
                self.v_usuario.get(),
                self.v_senha.get()
            )
            messagebox.showinfo('Sucesso', 'Configurações de banco salvas com sucesso!', parent=self.janela)
            self.janela.destroy()
        except Exception as e:
            messagebox.showerror('Erro', f'Não foi possível gravar o arquivo de configuração:\n{e}', parent=self.janela)