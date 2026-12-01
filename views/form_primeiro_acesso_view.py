import tkinter as tk
from tkinter import ttk, messagebox
from dao.usuario_dao import UsuarioDAO


class FormPrimeiroAcessoView:
    """
    Modal obrigatório exibido no primeiro login (ou após reset de senha / senha em texto puro).
    Só libera o acesso ao sistema se o utilizador gravar uma nova senha segura.
    """

    def __init__(self, root: tk.Tk, usuario, senha_atual_digitada: str):
        self.root = root
        self.usuario = usuario
        self.senha_atual_digitada = senha_atual_digitada
        self.senha_alterada_sucesso = False

        self.janela = tk.Toplevel(self.root)
        self.janela.title("Segurança — Definição de Nova Senha")
        self.janela.geometry("460x370")
        self.janela.configure(bg="#e9ecef")
        self.janela.resizable(False, False)
        self.janela.grab_set()
        self.janela.focus_force()

        self.janela.update_idletasks()
        x = (self.janela.winfo_screenwidth() // 2) - (460 // 2)
        y = (self.janela.winfo_screenheight() // 2) - (370 // 2)
        self.janela.geometry(f"+{x}+{y}")

        self.v_nova_senha = tk.StringVar()
        self.v_confirma_senha = tk.StringVar()
        self.v_mostrar = tk.BooleanVar(value=False)

        self._construir_interface()

    def _construir_interface(self):
        self.janela.rowconfigure(0, weight=1)
        self.janela.columnconfigure(0, weight=1)

        card = tk.Frame(self.janela, bg="#ffffff", bd=1, relief="solid", padx=25, pady=20)
        card.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        card.columnconfigure(0, weight=1)

        tk.Label(
            card,
            text="🔒 Troca Obrigatória de Senha",
            font=("Segoe UI", 14, "bold"),
            bg="#ffffff",
            fg="#212529",
        ).grid(row=0, column=0, sticky="w", pady=(0, 6))

        tk.Label(
            card,
            text=(
                f"Olá, {self.usuario.username}!\n"
                "Por segurança, defina uma nova senha pessoal antes de acessar o Proton ERP."
            ),
            font=("Segoe UI", 9),
            bg="#ffffff",
            fg="#6c757d",
            justify="left",
            wraplength=390,
        ).grid(row=1, column=0, sticky="w", pady=(0, 16))

        tk.Label(
            card, text="Nova Senha (mínimo 6 caracteres):",
            font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#495057"
        ).grid(row=2, column=0, sticky="w", pady=(0, 3))

        self.ent_nova = ttk.Entry(card, textvariable=self.v_nova_senha, font=("Segoe UI", 10), show="*")
        self.ent_nova.grid(row=3, column=0, sticky="ew", pady=(0, 12), ipady=3)
        self.ent_nova.focus_set()

        tk.Label(
            card, text="Confirmar Nova Senha:",
            font=("Segoe UI", 9, "bold"), bg="#ffffff", fg="#495057"
        ).grid(row=4, column=0, sticky="w", pady=(0, 3))

        self.ent_conf = ttk.Entry(card, textvariable=self.v_confirma_senha, font=("Segoe UI", 10), show="*")
        self.ent_conf.grid(row=5, column=0, sticky="ew", pady=(0, 8), ipady=3)

        tk.Checkbutton(
            card,
            text="Mostrar senhas",
            variable=self.v_mostrar,
            bg="#ffffff",
            fg="#495057",
            activebackground="#ffffff",
            command=self._alternar_visibilidade,
        ).grid(row=6, column=0, sticky="w", pady=(0, 12))

        rodape = tk.Frame(card, bg="#ffffff")
        rodape.grid(row=7, column=0, sticky="e", pady=(6, 0))

        tk.Button(
            rodape,
            text="Cancelar",
            font=("Segoe UI", 9, "bold"),
            bg="#ffffff",
            fg="#dc3545",
            bd=1,
            relief="solid",
            cursor="hand2",
            command=self.janela.destroy,
        ).pack(side="left", padx=(0, 10), ipadx=12, ipady=4)

        tk.Button(
            rodape,
            text="Salvar e Entrar ✔",
            font=("Segoe UI", 10, "bold"),
            bg="#198754",
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            command=self._confirmar_troca,
        ).pack(side="left", ipadx=14, ipady=5)

        self.janela.bind("<Return>", lambda e: self._confirmar_troca())

    def _alternar_visibilidade(self):
        caractere = "" if self.v_mostrar.get() else "*"
        self.ent_nova.config(show=caractere)
        self.ent_conf.config(show=caractere)

    def _confirmar_troca(self):
        nova = self.v_nova_senha.get().strip()
        confirma = self.v_confirma_senha.get().strip()

        if len(nova) < 6:
            messagebox.showwarning("Aviso", "A nova senha deve ter pelo menos 6 caracteres.", parent=self.janela)
            return

        if nova != confirma:
            messagebox.showwarning("Aviso", "A confirmação da senha não confere.", parent=self.janela)
            return

        if nova == self.senha_atual_digitada:
            messagebox.showwarning(
                "Senha Inválida",
                "A nova senha não pode ser igual à senha provisória atual.",
                parent=self.janela,
            )
            return

        try:
            UsuarioDAO().alterar_propria_senha(
                self.usuario.id,
                self.usuario.username,
                nova,
                origem_acao="PRIMEIRO_ACESSO",
            )
            self.usuario.status = "ATIVO"
            self.senha_alterada_sucesso = True
            messagebox.showinfo("Sucesso", "Nova senha definida com sucesso! Bem-vindo(a) ao Proton ERP.", parent=self.janela)
            self.janela.destroy()
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível atualizar a senha:\n{e}", parent=self.janela)