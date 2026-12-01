import tkinter as tk
from tkinter import ttk, messagebox


class FormUsuarioView:
    def __init__(
        self,
        root: tk.Tk,
        tabela_atualizacao=None,
        usuario_id=None,
        usuario_operador="Sistema"
    ):
        self.root = root
        self.tabela_atualizacao = tabela_atualizacao
        self.usuario_id = usuario_id
        self.usuario_operador = usuario_operador

        self.janela = tk.Toplevel(self.root)
        self.janela.title('Novo Utilizador' if not usuario_id else 'Editar Utilizador')
        self.janela.geometry('520x420')
        self.janela.configure(bg='#e9ecef')
        self.janela.grab_set()
        self.janela.focus_force()

        self.janela.update_idletasks()
        x = (self.janela.winfo_screenwidth() // 2) - (520 // 2)
        y = (self.janela.winfo_screenheight() // 2) - (420 // 2)
        self.janela.geometry(f'+{x}+{y}')

        self.fonte_normal = ('Segoe UI', 10)
        self.fonte_negrito = ('Segoe UI', 9, 'bold')
        self.branco = '#ffffff'
        self.cinza_escuro = '#495057'

        self.v_login = tk.StringVar()
        self.v_nivel = tk.StringVar(value='N2')
        self.v_status = tk.StringVar(value='PRIMEIRO_ACESSO' if not usuario_id else 'ATIVO')
        self.v_senha = tk.StringVar()
        self.v_confirma_senha = tk.StringVar()

        self.construir_interface()

        if self.usuario_id:
            self.preencher_dados()

    def construir_interface(self):
        self.janela.rowconfigure(0, weight=1)
        self.janela.columnconfigure(0, weight=1)

        frame_bg = tk.Frame(self.janela, bg=self.branco, bd=1, relief='solid')
        frame_bg.grid(row=0, column=0, sticky='nsew', padx=15, pady=15)
        frame_bg.columnconfigure(0, weight=1)
        frame_bg.columnconfigure(1, weight=1)

        titulo = 'Cadastrar Utilizador' if not self.usuario_id else 'Editar Utilizador do Sistema'
        tk.Label(
            frame_bg,
            text=titulo,
            font=('Segoe UI', 14, 'bold'),
            bg=self.branco,
            fg='#212529'
        ).grid(row=0, column=0, columnspan=2, sticky='w', padx=20, pady=(15, 12))

        # Login / E-mail
        tk.Label(
            frame_bg, text='Utilizador Corporativo (Ex: NOME_SOBRENOME):',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=1, column=0, columnspan=2, sticky='w', padx=20, pady=(4, 2))
        ttk.Entry(frame_bg, textvariable=self.v_login, font=self.fonte_normal).grid(
            row=2, column=0, columnspan=2, sticky='ew', padx=20, ipady=3
        )

        # Nível de Acesso | Status
        tk.Label(
            frame_bg, text='Nível de Acesso:',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=3, column=0, sticky='w', padx=(20, 8), pady=(12, 2))
        ttk.Combobox(
            frame_bg,
            textvariable=self.v_nivel,
            values=['MASTER', 'N2', 'TECNICO'],
            state='readonly',
            font=self.fonte_normal
        ).grid(row=4, column=0, sticky='ew', padx=(20, 8), ipady=3)

        tk.Label(
            frame_bg, text='Status da Conta:',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=3, column=1, sticky='w', padx=(8, 20), pady=(12, 2))
        ttk.Combobox(
            frame_bg,
            textvariable=self.v_status,
            values=['PRIMEIRO_ACESSO', 'ATIVO', 'INATIVO'],
            state='readonly',
            font=self.fonte_normal
        ).grid(row=4, column=1, sticky='ew', padx=(8, 20), ipady=3)

        # Senha e Confirmação
        lbl_txt_senha = 'Senha de Acesso:' if not self.usuario_id else 'Nova Senha (deixe vazio p/ manter):'
        tk.Label(
            frame_bg, text=lbl_txt_senha,
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=5, column=0, sticky='w', padx=(20, 8), pady=(12, 2))
        ttk.Entry(frame_bg, textvariable=self.v_senha, font=self.fonte_normal, show='*').grid(
            row=6, column=0, sticky='ew', padx=(20, 8), ipady=3
        )

        tk.Label(
            frame_bg, text='Confirmar Senha:',
            font=self.fonte_negrito, bg=self.branco, fg=self.cinza_escuro
        ).grid(row=5, column=1, sticky='w', padx=(8, 20), pady=(12, 2))
        ttk.Entry(frame_bg, textvariable=self.v_confirma_senha, font=self.fonte_normal, show='*').grid(
            row=6, column=1, sticky='ew', padx=(8, 20), ipady=3
        )

        frame_bg.rowconfigure(7, weight=1)

        # Botões
        frame_botoes = tk.Frame(frame_bg, bg=self.branco)
        frame_botoes.grid(row=8, column=0, columnspan=2, sticky='e', padx=20, pady=15)

        tk.Button(
            frame_botoes, text='Cancelar', font=('Segoe UI', 10, 'bold'),
            bg=self.branco, fg='#dc3545', bd=1, relief='solid', cursor='hand2',
            command=self.janela.destroy
        ).grid(row=0, column=0, padx=10, ipadx=14, ipady=4)

        tk.Button(
            frame_botoes, text='Salvar Utilizador ✔', font=('Segoe UI', 10, 'bold'),
            bg='#198754', fg='white', bd=0, cursor='hand2',
            command=self.salvar_usuario
        ).grid(row=0, column=1, ipadx=14, ipady=5)

    def preencher_dados(self):
        from dao.usuario_dao import UsuarioDAO
        u = UsuarioDAO().buscar_por_id(self.usuario_id)
        if u:
            self.v_login.set(u.username)
            self.v_nivel.set(u.nivel_acesso or 'TECNICO')
            self.v_status.set(u.status or 'ATIVO')

    def salvar_usuario(self):
        login = self.v_login.get().strip()
        nivel = self.v_nivel.get().strip()
        status = self.v_status.get().strip()
        senha = self.v_senha.get().strip()
        confirma = self.v_confirma_senha.get().strip()

        if not login:
            messagebox.showwarning('Aviso', 'Informe o E-mail / Utilizador.', parent=self.janela)
            return

        if not self.usuario_id and not senha:
            messagebox.showwarning('Aviso', 'A senha é obrigatória para novos utilizadores.', parent=self.janela)
            return

        if senha:
            if len(senha) < 6:
                messagebox.showwarning('Aviso', 'A senha deve ter pelo menos 6 caracteres.', parent=self.janela)
                return
            if senha != confirma:
                messagebox.showwarning('Aviso', 'A confirmação de senha não confere.', parent=self.janela)
                return
            # Se redefiniu a senha de uma conta ativa, exige troca no próximo login
            if self.usuario_id and status == 'ATIVO':
                status = 'PRIMEIRO_ACESSO'

        from models.usuario import Usuario
        from dao.usuario_dao import UsuarioDAO

        obj_usuario = Usuario(
            id_usuario=self.usuario_id if self.usuario_id else 0,
            username=login,
            senha='',
            nivel_acesso=nivel,
            status=status,
            data_criacao=''
        )

        try:
            UsuarioDAO().salvar(
                obj_usuario,
                nova_senha_pura=senha,
                usuario_operador=self.usuario_operador
            )
            messagebox.showinfo('Sucesso', 'Utilizador salvo com sucesso!', parent=self.janela)
            if self.tabela_atualizacao:
                self.tabela_atualizacao()
            self.janela.destroy()
        except Exception as e:
            messagebox.showerror('Erro', str(e), parent=self.janela)