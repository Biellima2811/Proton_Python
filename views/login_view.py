import tkinter as tk
from tkinter import messagebox
import os

from dao.usuario_dao import UsuarioDAO
from util.seguranca import Seguranca
from util.logger import LoggerAuditoria
from util.database import DatabaseConnection
from util.caminhos import caminho_gravavel, caminho_recurso


class LoginView:
    ARQUIVO_LEMBRAR = caminho_gravavel('ultimo_acesso.txt')

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Proton - Autenticação")
        self.root.geometry("400x400")
        self.root.configure(bg="#f8f9fa")

        self.centralizar_janela()

        self.var_username = tk.StringVar()
        self.var_senha = tk.StringVar()
        self.var_lembrar = tk.BooleanVar(value=False)

        self.ent_user = None
        self.ent_senha = None

        self._carregar_ultimo_usuario()
        self.construir_interface()

    def centralizar_janela(self):
        self.root.update_idletasks()
        largura = 700
        altura = 500
        x = (self.root.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.root.winfo_screenheight() // 2) - (altura // 2)
        self.root.geometry(f'{largura}x{altura}+{x}+{y}')

    def _carregar_ultimo_usuario(self):
        """Lê o último usuário salvo em ultimo_acesso.txt, se existir."""
        if os.path.exists(self.ARQUIVO_LEMBRAR):
            try:
                with open(self.ARQUIVO_LEMBRAR, 'r', encoding='utf-8') as f:
                    ultimo_user = f.read().strip()
                if ultimo_user:
                    self.var_username.set(ultimo_user)
                    self.var_lembrar.set(True)
            except Exception:
                pass

    def _atualizar_ultimo_usuario(self, username_digitado: str):
        """Grava ou remove o arquivo ultimo_acesso.txt conforme o checkbox."""
        try:
            if self.var_lembrar.get():
                with open(self.ARQUIVO_LEMBRAR, 'w', encoding='utf-8') as f:
                    f.write(username_digitado.strip())
            elif os.path.exists(self.ARQUIVO_LEMBRAR):
                os.remove(self.ARQUIVO_LEMBRAR)
        except Exception:
            pass

    def construir_interface(self):
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)

        box_principal = tk.Frame(self.root, bg='#ffffff', bd=0)
        box_principal.grid(row=0, column=0, sticky='nsew', padx=15, pady=35)

        box_principal.rowconfigure(0, weight=1)
        box_principal.columnconfigure(0, weight=4)
        box_principal.columnconfigure(1, weight=6)

        # =================================================================
        # LADO ESQUERDO (Logotipo e Títulos)
        # =================================================================
        box_esquerda = tk.Frame(box_principal, background='#f8f9fa')
        box_esquerda.grid(row=0, column=0, sticky='nsew')

        box_esquerda.columnconfigure(0, weight=1)
        box_esquerda.rowconfigure(0, weight=1)
        box_esquerda.rowconfigure(1, weight=0)
        box_esquerda.rowconfigure(2, weight=0)
        box_esquerda.rowconfigure(3, weight=0)
        box_esquerda.rowconfigure(4, weight=1)
        box_esquerda.rowconfigure(5, weight=0)

        caminho_imagem = caminho_recurso(os.path.join('images', 'icone.png'))
        if os.path.exists(caminho_imagem):
            self.img_logo = tk.PhotoImage(file=caminho_imagem)
            self.img_logo = self.img_logo.subsample(2, 2)
            lbl_img = tk.Label(box_esquerda, image=self.img_logo, bg='#f8f9fa')
            lbl_img.grid(row=1, column=0, pady=(0, 10))
        else:
            lbl_img = tk.Label(box_esquerda, text="[ LOGO ]", font='Helvetica 30', bg="#f8f9fa", fg='#adb5bd')
            lbl_img.grid(row=1, column=0, pady=(0, 10))

        tk.Label(box_esquerda, text="PROTON", font=("Helvetica", 32, "bold"), bg="#f8f9fa", fg="#2b3035").grid(row=2, column=0, pady=(10, 0))
        tk.Label(box_esquerda, text="ERP & Cloud Management", font=("Helvetica", 14), bg="#f8f9fa", fg="#6c757d").grid(row=3, column=0)

        tk.Label(
            box_esquerda,
            text="© 2026 - Desenvolvido por Gabriel Levi\nTodos os direitos reservados.",
            font=("Helvetica", 9), bg="#f8f9fa", fg="#adb5bd"
        ).grid(row=5, column=0, pady=20)

        # =================================================================
        # LADO DIREITO (Formulário)
        # =================================================================
        box_direita = tk.Frame(box_principal, bg='#ffffff')
        box_direita.grid(row=0, column=1, sticky='nsew', padx=40)

        box_direita.columnconfigure(0, weight=1)
        box_direita.rowconfigure(0, weight=1)
        box_direita.rowconfigure(1, weight=0)
        box_direita.rowconfigure(2, weight=0)
        box_direita.rowconfigure(3, weight=0)
        box_direita.rowconfigure(4, weight=0)
        box_direita.rowconfigure(5, weight=0)
        box_direita.rowconfigure(6, weight=0)
        box_direita.rowconfigure(7, weight=0)
        box_direita.rowconfigure(8, weight=0)
        box_direita.rowconfigure(9, weight=1)
        box_direita.rowconfigure(10, weight=0)

        tk.Label(box_direita, text='Autenticação Corporativa', font='Helvetica 20 bold', bg='#ffffff', fg='#495057').grid(row=1, column=0, pady=(0, 30))

        # Campo Usuário
        tk.Label(box_direita, text='Usuário:', font='Helvetica 10 bold', bg='#ffffff', fg='#495057').grid(row=2, column=0, sticky='w')
        self.ent_user = tk.Entry(box_direita, textvariable=self.var_username, font='Helvetica 12', bg='#f8f9fa', relief='solid', bd=1)
        self.ent_user.grid(row=3, column=0, sticky='ew', pady=(2, 15), ipady=8)

        # Campo Senha
        tk.Label(box_direita, text='Senha de Acesso:', font='Helvetica 10 bold', bg="#ffffff", fg="#495057").grid(row=4, column=0, sticky='w')
        self.ent_senha = tk.Entry(box_direita, textvariable=self.var_senha, font='Helvetica 12', bg="#f8f9fa", relief="solid", bd=1, show="*")
        self.ent_senha.grid(row=5, column=0, sticky='ew', pady=(2, 5), ipady=8)

        # Opções (Lembrar / Esqueci)
        box_opcoes = tk.Frame(box_direita, bg='#ffffff')
        box_opcoes.grid(row=6, column=0, sticky='ew', pady=(0, 20))
        box_opcoes.columnconfigure(0, weight=1)
        box_opcoes.rowconfigure(1, weight=1)

        chk_lembrar = tk.Checkbutton(
            box_opcoes, text='Lembrar meu usuário', variable=self.var_lembrar,
            bg="#ffffff", fg="#495057", activebackground="#ffffff"
        )
        chk_lembrar.grid(row=0, column=0, sticky='w')

        lbl_esqueci = tk.Label(box_opcoes, text='Esqueci a senha', font=("Helvetica", 9, "underline"), bg="#ffffff", fg="#0d6efd", cursor="hand2")
        lbl_esqueci.grid(row=0, column=1, sticky='e')
        lbl_esqueci.bind(
            '<Button-1>',
            lambda e: messagebox.showinfo('Recuperação de Senha', 'Solicite a redefinição da sua senha a um administrador (Gestor e N2).')
        )

        # Botão Acessar
        btn_entrar = tk.Button(
            box_direita, text='Acessar Sistema', bg="#0d6efd", fg="white",
            font=("Helvetica", 13, "bold"), relief="flat", cursor="hand2", command=self.efetuar_login
        )
        btn_entrar.grid(row=7, column=0, sticky='ew', pady=(10, 10), ipady=6)

        # Botão Sair
        btn_sair = tk.Button(
            box_direita, text='Sair / Fechar', bg="#ffffff", fg="#6c757d",
            font=("Helvetica", 12, "bold"), relief="solid", bd=1, cursor="hand2", command=self.root.destroy
        )
        btn_sair.grid(row=8, column=0, sticky='ew', ipady=5)

        # Rodapé Direito (Configurar Banco)
        lbl_config = tk.Label(
            box_direita, text="⚙ Configurar Acesso ao Banco de Dados",
            font=("Helvetica", 10), bg="#ffffff", fg="#6c757d", cursor="hand2"
        )
        lbl_config.grid(row=10, column=0, pady=20)
        lbl_config.bind("<Button-1>", lambda e: self.abrir_config_banco())

        # Foco inteligente: se já lembrou o usuário, foca direto na senha
        if self.var_username.get():
            self.ent_senha.focus_set()
        else:
            self.ent_user.focus_set()

        # Permite dar Enter para logar
        self.root.bind('<Return>', lambda event: self.efetuar_login())

    def efetuar_login(self):
        username_digitado = self.var_username.get().strip()
        senha_digitada = self.var_senha.get().strip()

        if not username_digitado or not senha_digitada:
            messagebox.showwarning("Atenção", "Preencha o usuário e a senha!")
            return

        conn_teste = DatabaseConnection.get_connection()
        if conn_teste is None:
            messagebox.showerror(
                "Sem Conexão com o Servidor",
                "Não foi possível conectar ao banco de dados PostgreSQL.\n\n"
                "Clique em '⚙ Configurar Acesso ao Banco de Dados' no rodapé para ajustar o IP e a senha do servidor."
            )
            return
        conn_teste.close()

        dao = UsuarioDAO()
        usuario = dao.buscar_por_username(username_digitado)

        if usuario:
            status_atual = str(usuario.status).upper().strip()

            # Bloqueia apenas contas INATIVAS (permite ATIVO e PRIMEIRO_ACESSO)
            if status_atual not in ("ATIVO", "PRIMEIRO_ACESSO"):
                messagebox.showerror("Conta Bloqueada", "Este utilizador está INATIVO. Contacte um administrador.")
                LoggerAuditoria.registrar(username_digitado, "LOGIN_BLOQUEADO", "Tentativa de login com conta inativa.")
                return

            if Seguranca.verificar_senha(senha_digitada, usuario.senha):
                # Exige troca se o status for PRIMEIRO_ACESSO ou se a senha no banco ainda estiver em texto puro
                precisa_trocar_senha = (
                    status_atual == "PRIMEIRO_ACESSO"
                    or not str(usuario.senha).startswith("$")
                )

                if precisa_trocar_senha:
                    self.root.unbind('<Return>')
                    from views.form_primeiro_acesso_view import FormPrimeiroAcessoView
                    modal_troca = FormPrimeiroAcessoView(self.root, usuario, senha_digitada)
                    self.root.wait_window(modal_troca.janela)

                    # Se fechou a janela sem definir nova senha, cancela a entrada e restaura o Enter
                    if not modal_troca.senha_alterada_sucesso:
                        self.var_senha.set("")
                        self.root.bind('<Return>', lambda event: self.efetuar_login())
                        return

                self._atualizar_ultimo_usuario(username_digitado)
                LoggerAuditoria.registrar(usuario.username, "LOGIN", "Usuário acessou o sistema com sucesso.")

                if not precisa_trocar_senha:
                    messagebox.showinfo("Sucesso", f"Bem-vindo(a), {usuario.username}!")

                self.root.unbind('<Return>')

                for widget in self.root.winfo_children():
                    widget.destroy()

                from views.main_view import MainView
                MainView(self.root, usuario)
            else:
                messagebox.showerror("Acesso Negado", "Usuário ou senha incorretos.")
                LoggerAuditoria.registrar(username_digitado, "LOGIN_FALHO", "Tentativa de acesso com senha inválida.")
        else:
            messagebox.showerror("Acesso Negado", "Usuário ou senha incorretos.")
            LoggerAuditoria.registrar(username_digitado, "LOGIN_FALHO", "Usuário inexistente.")

    def abrir_config_banco(self):
        from views.form_config_banco_view import FormConfigBancoView
        FormConfigBancoView(self.root)