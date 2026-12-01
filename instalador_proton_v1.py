import os
import sys
import shutil
import threading
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from datetime import datetime


class InstaladorProtonApp:
    """
    Instalador e Atualizador Oficial do Proton ERP.
    Sincroniza apenas arquivos novos ou alterados do servidor para C:\Proton_ERP,
    exibe progresso real e log em tempo real, cria atalho na Área de Trabalho
    e pergunta ao final se o utilizador deseja iniciar o programa.
    """

    ORIGEM_PADRAO = r"\\132.226.255.120\Proton_ERP\Atual"
    DESTINO_PADRAO = r"C:\Proton_ERP"
    EXECUTAVEL_NOME = "Proton.exe"

    # Arquivos locais do utilizador que nunca devem ser sobrescritos ou apagados se já existirem
    ARQUIVOS_PRESERVAR = {
        "ultimo_acesso.txt",
        "auditoria_proton.log",
        "config_banco.properties",
    }

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Proton ERP - Instalador e Atualizador Oficial")
        self.root.geometry("680x510")
        self.root.configure(bg="#0b0e14")
        self.root.resizable(False, False)

        self._centralizar_janela(680, 510)

        self.var_status = tk.StringVar(value="Preparando verificação do Proton ERP...")
        self.var_percentual = tk.StringVar(value="0%")
        self.var_progresso = tk.DoubleVar(value=0.0)
        self.var_criar_atalho = tk.BooleanVar(value=True)

        self.em_execucao = False
        self._construir_interface()

        # Inicia automaticamente 400ms após abrir a tela
        self.root.after(400, self.iniciar_processo_thread)

    def _centralizar_janela(self, largura: int, altura: int):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.root.winfo_screenheight() // 2) - (altura // 2)
        self.root.geometry(f"{largura}x{altura}+{x}+{y}")

    def _caminho_recurso(self, relativo: str) -> str:
        if getattr(sys, "frozen", False):
            base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
        else:
            base = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, relativo)

    def _construir_interface(self):
        # Cabeçalho escuro
        header = tk.Frame(self.root, bg="#0b0e14", padx=25, pady=18)
        header.pack(fill="x")

        caminho_icone = self._caminho_recurso(os.path.join("images", "icone.png"))
        if os.path.exists(caminho_icone):
            try:
                self.img_logo = tk.PhotoImage(file=caminho_icone).subsample(4, 4)
                tk.Label(header, image=self.img_logo, bg="#0b0e14").pack(side="left", padx=(0, 14))
            except Exception:
                pass

        bloco_titulos = tk.Frame(header, bg="#0b0e14")
        bloco_titulos.pack(side="left", fill="x")

        tk.Label(
            bloco_titulos,
            text="PROTON ERP — INSTALADOR OFICIAL",
            font=("Segoe UI", 15, "bold"),
            bg="#0b0e14",
            fg="#ffffff",
        ).pack(anchor="w")

        tk.Label(
            bloco_titulos,
            text=f"Origem: {self.ORIGEM_PADRAO}   ➜   Destino: {self.DESTINO_PADRAO}",
            font=("Segoe UI", 8),
            bg="#0b0e14",
            fg="#9ca3af",
        ).pack(anchor="w", pady=(2, 0))

        # Corpo claro
        corpo = tk.Frame(self.root, bg="#ffffff", padx=25, pady=18)
        corpo.pack(fill="both", expand=True)

        # Linha Status + Percentual
        linha_topo_prog = tk.Frame(corpo, bg="#ffffff")
        linha_topo_prog.pack(fill="x")

        tk.Label(
            linha_topo_prog,
            textvariable=self.var_status,
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#212529",
        ).pack(side="left")

        tk.Label(
            linha_topo_prog,
            textvariable=self.var_percentual,
            font=("Segoe UI", 10, "bold"),
            bg="#ffffff",
            fg="#0d6efd",
        ).pack(side="right")

        # Barra de Progresso
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure(
            "Instalador.Horizontal.TProgressbar",
            troughcolor="#e9ecef",
            background="#0d6efd",
            bordercolor="#e9ecef",
            lightcolor="#0d6efd",
            darkcolor="#0d6efd",
            thickness=18,
        )

        self.barra = ttk.Progressbar(
            corpo,
            style="Instalador.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            maximum=100,
            variable=self.var_progresso,
        )
        self.barra.pack(fill="x", pady=(8, 14))

        # Painel de Log em Tempo Real
        tk.Label(
            corpo,
            text="Detalhes da execução em tempo real:",
            font=("Segoe UI", 9, "bold"),
            bg="#ffffff",
            fg="#495057",
        ).pack(anchor="w", pady=(0, 4))

        self.txt_log = ScrolledText(
            corpo,
            height=12,
            font=("Consolas", 9),
            bg="#f8f9fa",
            fg="#212529",
            relief="solid",
            bd=1,
            state="disabled",
        )
        self.txt_log.pack(fill="both", expand=True)

        # Rodapé
        rodape = tk.Frame(corpo, bg="#ffffff")
        rodape.pack(fill="x", pady=(12, 0))

        self.chk_atalho = tk.Checkbutton(
            rodape,
            text="Criar / atualizar atalho 'Proton ERP' na Área de Trabalho",
            variable=self.var_criar_atalho,
            font=("Segoe UI", 9),
            bg="#ffffff",
            fg="#495057",
            activebackground="#ffffff",
        )
        self.chk_atalho.pack(side="left")

        self.btn_fechar = tk.Button(
            rodape,
            text="Fechar",
            font=("Segoe UI", 9, "bold"),
            bg="#6c757d",
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            state="disabled",
            command=self.root.destroy,
        )
        self.btn_fechar.pack(side="right", ipadx=14, ipady=4)

        self.btn_iniciar = tk.Button(
            rodape,
            text="Iniciar Proton ERP ▶",
            font=("Segoe UI", 9, "bold"),
            bg="#198754",
            fg="#ffffff",
            bd=0,
            cursor="hand2",
            command=self._abrir_proton_direto,
        )
        # Fica oculto até concluir a sincronização
        self.exe_final_pronto = None

    # =========================================================
    # HELPERS DE ATUALIZAÇÃO SEGURA DA INTERFACE (THREAD-SAFE)
    # =========================================================
    def registrar_log(self, mensagem: str):
        hora = datetime.now().strftime("%H:%M:%S")
        linha = f"[{hora}] {mensagem}\n"

        def _append():
            self.txt_log.config(state="normal")
            self.txt_log.insert("end", linha)
            self.txt_log.see("end")
            self.txt_log.config(state="disabled")

        self.root.after(0, _append)

    def atualizar_progresso(self, valor: float, texto_status: str = None):
        def _upd():
            v = max(0.0, min(100.0, valor))
            self.var_progresso.set(v)
            self.var_percentual.set(f"{int(v)}%")
            if texto_status:
                self.var_status.set(texto_status)

        self.root.after(0, _upd)

    # =========================================================
    # MOTOR DE SINCRONIZAÇÃO E INSTALAÇÃO EM BACKGROUND
    # =========================================================
    def iniciar_processo_thread(self):
        if self.em_execucao:
            return
        self.em_execucao = True
        t = threading.Thread(target=self._executar_instalacao, daemon=True)
        t.start()

    def _precisa_copiar(self, arq_origem: str, arq_destino: str, nome_arq: str) -> bool:
        """Verifica se o arquivo precisa ser copiado (novo ou modificado)."""
        if nome_arq in self.ARQUIVOS_PRESERVAR and os.path.exists(arq_destino):
            return False

        if not os.path.exists(arq_destino):
            return True

        try:
            stat_orig = os.stat(arq_origem)
            stat_dest = os.stat(arq_destino)
            if stat_orig.st_size != stat_dest.st_size:
                return True
            if abs(stat_orig.st_mtime - stat_dest.st_mtime) > 2.0:
                return True
            return False
        except OSError:
            return True

    def _criar_atalho_desktop(self, caminho_exe_local: str):
        """Cria um atalho (.lnk) na Área de Trabalho do utilizador."""
        try:
            # Se o instalador estiver compilado (.exe), o atalho aponta para ele mesmo
            # (assim toda abertura já verifica atualizações); caso contrário, aponta para o Proton.exe local.
            alvo_atalho = sys.executable if getattr(sys, "frozen", False) else caminho_exe_local
            pasta_trabalho = os.path.dirname(alvo_atalho)

            ps_script = (
                "$ws = New-Object -ComObject WScript.Shell; "
                "$desk = [Environment]::GetFolderPath('Desktop'); "
                "$lnk = Join-Path $desk 'Proton ERP.lnk'; "
                "$s = $ws.CreateShortcut($lnk); "
                f"$s.TargetPath = '{alvo_atalho}'; "
                f"$s.WorkingDirectory = '{pasta_trabalho}'; "
                f"$s.IconLocation = '{caminho_exe_local},0'; "
                "$s.Description = 'Proton ERP - Gestão de Infraestrutura'; "
                "$s.Save()"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
                check=False,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            self.registrar_log("Atalho 'Proton ERP' criado/atualizado na Área de Trabalho.")
        except Exception as e:
            self.registrar_log(f"Aviso: não foi possível criar o atalho automaticamente ({e}).")

    def _executar_instalacao(self):
        exe_local = os.path.join(self.DESTINO_PADRAO, self.EXECUTAVEL_NOME)

        # 1. Verificar acesso à pasta do servidor
        self.atualizar_progresso(5, "Conectando ao servidor oficial de distribuição...")
        self.registrar_log(f"Verificando conexão com: {self.ORIGEM_PADRAO}")

        if not os.path.isdir(self.ORIGEM_PADRAO):
            self.registrar_log("AVISO: Servidor de atualização indisponível ou sem VPN ativa.")
            self.atualizar_progresso(100, "Servidor inacessível no momento.")
            self.root.after(0, lambda: self._finalizar_offline(exe_local))
            return

        # 2. Mapear arquivos na pasta Atual do servidor
        self.atualizar_progresso(12, "Mapeando arquivos da versão oficial...")
        self.registrar_log("Conexão estabelecida! Listando arquivos do pacote...")

        lista_arquivos = []
        relativos_origem = set()

        for raiz, _, arquivos in os.walk(self.ORIGEM_PADRAO):
            for arq in arquivos:
                caminho_completo_orig = os.path.join(raiz, arq)
                caminho_relativo = os.path.relpath(caminho_completo_orig, self.ORIGEM_PADRAO)
                lista_arquivos.append((caminho_completo_orig, caminho_relativo, arq))
                relativos_origem.add(caminho_relativo.lower())

        if not lista_arquivos:
            self.registrar_log("ERRO: A pasta 'Atual' no servidor está vazia!")
            self.atualizar_progresso(100, "Falha: pasta de origem vazia.")
            msg_vazia = (
                "A pasta 'Atual' no servidor ainda não contém os arquivos do Proton.\n\n"
                "Publique os arquivos gerados pelo PyInstaller dentro de 'Atual'."
            )
            self.root.after(0, lambda: self._habilitar_saida_erro(msg_vazia))
            return

        os.makedirs(self.DESTINO_PADRAO, exist_ok=True)
        total = len(lista_arquivos)
        copiados = 0
        ignorados = 0

        self.registrar_log(f"Pacote validado: {total} arquivos verificados na origem.")

        # 3. Copiar arquivos novos/alterados com barra de progresso em tempo real (15% -> 90%)
        try:
            for indice, (orig, rel, nome_arq) in enumerate(lista_arquivos, start=1):
                dest = os.path.join(self.DESTINO_PADRAO, rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)

                perc = 15.0 + ((indice / total) * 75.0)

                if self._precisa_copiar(orig, dest, nome_arq):
                    self.atualizar_progresso(perc, f"Copiando ({indice}/{total}): {nome_arq}")
                    self.registrar_log(f"[ATUALIZADO] {rel}")
                    shutil.copy2(orig, dest)
                    copiados += 1
                else:
                    ignorados += 1
                    if indice % 15 == 0 or indice == total:
                        self.atualizar_progresso(perc, f"Verificando arquivos locais ({indice}/{total})...")
        except PermissionError as e:
            self.registrar_log(f"ERRO DE PERMISSÃO: {e}")
            msg_aberto = (
                "Não foi possível atualizar os arquivos porque o Proton ERP já está aberto neste computador.\n\n"
                "Feche o Proton ERP e execute o instalador novamente."
            )
            self.root.after(0, lambda: self._habilitar_saida_erro(msg_aberto))
            return
        except Exception as e:
            self.registrar_log(f"ERRO INESPERADO NA CÓPIA: {e}")
            self.root.after(0, lambda: self._habilitar_saida_erro(f"Falha durante a cópia dos arquivos:\n{e}"))
            return

        # 4. Limpar arquivos obsoletos que saíram de versões novas (preservando configurações locais)
        self.atualizar_progresso(93, "Limpando arquivos antigos obsoletos...")
        removidos = 0
        for raiz_d, _, arquivos_d in os.walk(self.DESTINO_PADRAO, topdown=False):
            for arq_d in arquivos_d:
                if arq_d in self.ARQUIVOS_PRESERVAR:
                    continue
                caminho_d = os.path.join(raiz_d, arq_d)
                rel_d = os.path.relpath(caminho_d, self.DESTINO_PADRAO).lower()
                if rel_d not in relativos_origem:
                    try:
                        os.remove(caminho_d)
                        removidos += 1
                        self.registrar_log(f"[REMOVIDO OBSOLETO] {rel_d}")
                    except OSError:
                        pass

        # 5. Criar atalho na Área de Trabalho (se marcado)
        if self.var_criar_atalho.get() and os.path.exists(exe_local):
            self.atualizar_progresso(97, "Configurando atalho na Área de Trabalho...")
            self._criar_atalho_desktop(exe_local)

        # 6. Finalização
        self.atualizar_progresso(100, "Instalação / atualização concluída com sucesso!")
        self.registrar_log(
            f"Resumo final -> Copiados: {copiados} | Mantidos (já iguais): {ignorados} | Removidos: {removidos}"
        )

        self.root.after(200, lambda: self._perguntar_iniciar(exe_local))

    # =========================================================
    # DIÁLOGOS FINAIS E ABERTURA DO SISTEMA
    # =========================================================
    def _abrir_proton_direto(self):
        if self.exe_final_pronto and os.path.exists(self.exe_final_pronto):
            try:
                subprocess.Popen([self.exe_final_pronto], cwd=self.DESTINO_PADRAO)
                self.root.destroy()
            except Exception as e:
                messagebox.showerror("Erro ao Iniciar", f"Não foi possível abrir o Proton.exe:\n{e}", parent=self.root)

    def _habilitar_saida_erro(self, msg: str):
        self.btn_fechar.config(state="normal", bg="#dc3545")
        messagebox.showerror("Erro no Instalador", msg, parent=self.root)

    def _finalizar_offline(self, exe_local: str):
        self.btn_fechar.config(state="normal")
        if os.path.exists(exe_local):
            self.exe_final_pronto = exe_local
            self.btn_iniciar.pack(side="right", padx=(0, 8), ipadx=14, ipady=4)
            iniciar = messagebox.askyesno(
                "Servidor Indisponível",
                "Não foi possível conectar ao servidor de atualização (verifique sua VPN).\n\n"
                "Deseja iniciar a versão já instalada localmente no seu computador?",
                parent=self.root,
            )
            if iniciar:
                self._abrir_proton_direto()
        else:
            messagebox.showerror(
                "Sem Conexão",
                f"Não foi possível acessar {self.ORIGEM_PADRAO} e o Proton ainda não está instalado neste computador.\n\n"
                "Conecte-se à rede/VPN e tente novamente.",
                parent=self.root,
            )

    def _perguntar_iniciar(self, exe_local: str):
        self.btn_fechar.config(state="normal")

        if not os.path.exists(exe_local):
            messagebox.showwarning(
                "Executável Não Encontrado",
                f"Os arquivos foram sincronizados, mas '{self.EXECUTAVEL_NOME}' não foi localizado em {self.DESTINO_PADRAO}.",
                parent=self.root,
            )
            return

        self.exe_final_pronto = exe_local
        self.btn_iniciar.pack(side="right", padx=(0, 8), ipadx=14, ipady=4)

        deseja_abrir = messagebox.askyesno(
            "Instalação Concluída",
            "O Proton ERP foi verificado e atualizado com sucesso!\n\n"
            "Deseja iniciar o programa agora?",
            parent=self.root,
        )
        if deseja_abrir:
            self._abrir_proton_direto()


if __name__ == "__main__":
    janela = tk.Tk()
    app = InstaladorProtonApp(janela)
    janela.mainloop()