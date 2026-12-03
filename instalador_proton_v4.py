import os
import sys
import shutil
import threading
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
from datetime import datetime


class InstaladorProtonApp:
    """
    Instalador e Atualizador Oficial Turbo do Proton ERP (v3).
    Melhorias de Alta Performance e Execução Local:
      1. Cópia paralela multi-thread (8 workers simultâneos) — até 8x mais rápido via SMB/VPN.
      2. UI em lote (batching de logs a cada 120ms) — elimina gargalo visual do Tkinter em 6.000+ arquivos.
      3. Atalho na Área de Trabalho aponta SEMPRE para C:\Proton_ERP\Proton.exe (100% local e instantâneo!).
      4. Mantém uma cópia local do próprio Instalador_Proton.exe em C:\Proton_ERP para auto-updates futuros.
    """

    ORIGEM_PADRAO = r"\\132.226.255.120\Proton_ERP\Atual"
    DESTINO_PADRAO = r"C:\Proton_ERP"
    EXECUTAVEL_NOME = "Proton.exe"
    MAX_THREADS_COPIA = 8

    # Arquivos locais do utilizador que NUNCA devem ser sobrescritos ou apagados se já existirem
    ARQUIVOS_PRESERVAR = {
        "ultimo_acesso.txt",
        "auditoria_proton.log",
        "config_banco.properties",
        "update_pendente.flag",
        "Instalador_Proton.exe",
    }

    def __init__(self, root: tk.Tk, modo_automatico: bool = False):
        self.root = root
        self.modo_automatico = modo_automatico
        self.root.title("Proton ERP - Instalador e Atualizador Oficial (Turbo)")
        self._aplicar_icone_janela()
        self.root.geometry("680x510")
        self.root.configure(bg="#0b0e14")
        self.root.resizable(False, False)

        self._centralizar_janela(680, 510)

        self.var_status = tk.StringVar(value="Preparando sincronização rápida do Proton ERP...")
        self.var_percentual = tk.StringVar(value="0%")
        self.var_progresso = tk.DoubleVar(value=0.0)
        self.var_criar_atalho = tk.BooleanVar(value=True)

        self._fila_logs = []
        self._lock_logs = threading.Lock()
        self.em_execucao = False
        self.exe_final_pronto = None

        self._construir_interface()
        self._ciclo_flush_logs()

        # Inicia automaticamente após abrir a tela
        self.root.after(250, self.iniciar_processo_thread)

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

    def _aplicar_icone_janela(self):
        cam_ico = self._caminho_recurso(os.path.join("images", "icone.ico"))
        cam_png = self._caminho_recurso(os.path.join("images", "icone.png"))
        if os.name == "nt" and os.path.exists(cam_ico):
            try:
                self.root.iconbitmap(default=cam_ico)
            except Exception:
                pass
        if os.path.exists(cam_png):
            try:
                self._icone_ref = tk.PhotoImage(master=self.root, file=cam_png)
                self.root.iconphoto(True, self._icone_ref)
            except Exception:
                pass

    def _construir_interface(self):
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
            text=f"Origem: {self.ORIGEM_PADRAO}   ➜   Execução Local: {self.DESTINO_PADRAO}",
            font=("Segoe UI", 8),
            bg="#0b0e14",
            fg="#9ca3af",
        ).pack(anchor="w", pady=(2, 0))

        corpo = tk.Frame(self.root, bg="#ffffff", padx=25, pady=18)
        corpo.pack(fill="both", expand=True)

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

        tk.Label(
            corpo,
            text="Detalhes da execução em tempo real (Motor Paralelo Multi-Thread):",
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

        rodape = tk.Frame(corpo, bg="#ffffff")
        rodape.pack(fill="x", pady=(12, 0))

        self.chk_atalho = tk.Checkbutton(
            rodape,
            text="Criar / atualizar atalho local 'Proton ERP' na Área de Trabalho",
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

    # =========================================================
    # BUFFER DE LOGS EM LOTE (EVITA LENTIDÃO NA INTERFACE)
    # =========================================================
    def registrar_log(self, mensagem: str):
        hora = datetime.now().strftime("%H:%M:%S")
        with self._lock_logs:
            self._fila_logs.append(f"[{hora}] {mensagem}\n")

    def _ciclo_flush_logs(self):
        with self._lock_logs:
            if self._fila_logs:
                bloco = "".join(self._fila_logs[-120:])  # Mantém fluidez mesmo se vierem 500 itens de uma vez
                self._fila_logs.clear()
            else:
                bloco = ""

        if bloco and self.txt_log.winfo_exists():
            self.txt_log.config(state="normal")
            self.txt_log.insert("end", bloco)
            self.txt_log.see("end")
            self.txt_log.config(state="disabled")

        if self.root.winfo_exists():
            self.root.after(120, self._ciclo_flush_logs)

    def atualizar_progresso(self, valor: float, texto_status: str = None):
        def _upd():
            if not self.root.winfo_exists():
                return
            v = max(0.0, min(100.0, valor))
            self.var_progresso.set(v)
            self.var_percentual.set(f"{int(v)}%")
            if texto_status:
                self.var_status.set(texto_status)

        self.root.after(0, _upd)

    # =========================================================
    # VARREDURA RÁPIDA COM os.scandir (MUITO MAIS RÁPIDO EM SMB)
    # =========================================================
    def _listar_arquivos_rapido(self, pasta_raiz: str) -> dict:
        """
        Retorna dict {caminho_relativo_lower: (caminho_completo, caminho_relativo, nome_arq, tamanho, mtime)}
        usando os.scandir(), que já traz tamanho/mtime na mesma chamada de rede SMB sem dar stat() extra!
        """
        mapa = {}
        pilha = [pasta_raiz]
        while pilha:
            atual = pilha.pop()
            try:
                with os.scandir(atual) as it:
                    for entry in it:
                        if entry.is_dir(follow_symlinks=False):
                            pilha.append(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            st = entry.stat(follow_symlinks=False)
                            rel = os.path.relpath(entry.path, pasta_raiz)
                            mapa[rel.lower()] = (entry.path, rel, entry.name, st.st_size, st.st_mtime)
            except OSError:
                continue
        return mapa

    def _criar_atalho_desktop_local(self, caminho_exe_local: str):
        """
        Cria o atalho 'Proton ERP.lnk' apontando SEMPRE para C:\Proton_ERP\Proton.exe (100% Local!).
        Assim o utilizador abre o sistema direto do SSD/HD local sem depender da pasta da rede.
        """
        try:
            pasta_local = os.path.dirname(caminho_exe_local)
            ico_cand_1 = os.path.join(pasta_local, '_internal', 'images', 'icone.ico')
            ico_cand_2 = os.path.join(pasta_local, 'images', 'icone.ico')
            if os.path.exists(ico_cand_1):
                icone_atalho = ico_cand_1
            elif os.path.exists(ico_cand_2):
                icone_atalho = ico_cand_2
            else:
                icone_atalho = f'{caminho_exe_local},0'
            ps_script = (
                "$ws = New-Object -ComObject WScript.Shell; "
                "$desk = [Environment]::GetFolderPath('Desktop'); "
                "$lnk = Join-Path $desk 'Proton ERP.lnk'; "
                "$s = $ws.CreateShortcut($lnk); "
                f"$s.TargetPath = '{caminho_exe_local}'; "
                f"$s.WorkingDirectory = '{pasta_local}'; "
                f"$s.IconLocation = '{icone_atalho}'; "
                "$s.Description = 'Proton ERP - Gestão de Infraestrutura (Execução Local)'; "
                "$s.Save()"
            )
            subprocess.run(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_script],
                check=False,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            self.registrar_log(f"Atalho local configurado -> {caminho_exe_local}")
        except Exception as e:
            self.registrar_log(f"Aviso: não foi possível criar o atalho automaticamente ({e}).")

    def _copiar_proprio_instalador_para_local(self):
        """Guarda uma cópia do Instalador_Proton.exe dentro de C:\Proton_ERP para auto-updates rápidos."""
        try:
            if getattr(sys, "frozen", False):
                meu_exe = os.path.abspath(sys.executable)
                destino_inst = os.path.join(self.DESTINO_PADRAO, "Instalador_Proton.exe")
                if os.path.normcase(meu_exe) != os.path.normcase(destino_inst):
                    shutil.copy2(meu_exe, destino_inst)
        except Exception:
            pass

    def iniciar_processo_thread(self):
        if self.em_execucao:
            return
        self.em_execucao = True
        threading.Thread(target=self._executar_instalacao, daemon=True).start()

    def _executar_instalacao(self):
        inicio_t = datetime.now()
        exe_local = os.path.join(self.DESTINO_PADRAO, self.EXECUTAVEL_NOME)

        # Se veio disparado pelo próprio Proton ao fechar para atualizar, aguarda 1.2s para liberar lock do .exe
        if self.modo_automatico:
            import time
            time.sleep(1.2)

        self.atualizar_progresso(5, "Conectando ao servidor oficial de distribuição...")
        self.registrar_log(f"Verificando servidor: {self.ORIGEM_PADRAO}")

        if not os.path.isdir(self.ORIGEM_PADRAO):
            self.registrar_log("AVISO: Servidor indisponível ou sem VPN ativa.")
            self.atualizar_progresso(100, "Servidor inacessível no momento.")
            self.root.after(0, lambda: self._finalizar_offline(exe_local))
            return

        # 1. Mapeamento rápido de Origem e Destino em memória (os.scandir)
        self.atualizar_progresso(12, "Mapeando pacote da rede e instalação local...")
        mapa_origem = self._listar_arquivos_rapido(self.ORIGEM_PADRAO)

        if not mapa_origem:
            self.registrar_log("ERRO: A pasta 'Atual' no servidor está vazia!")
            self.atualizar_progresso(100, "Falha: pasta de origem vazia.")
            msg_vazia = (
                "A pasta 'Atual' no servidor ainda não contém os arquivos do Proton.\n\n"
                "Publique os arquivos gerados pelo PyInstaller dentro de 'Atual'."
            )
            self.root.after(0, lambda: self._habilitar_saida_erro(msg_vazia))
            return

        os.makedirs(self.DESTINO_PADRAO, exist_ok=True)
        mapa_destino = self._listar_arquivos_rapido(self.DESTINO_PADRAO)

        # 2. Filtra apenas os arquivos que realmente mudaram ou são novos
        arquivos_para_copiar = []
        pastas_criar = set()
        ignorados = 0

        for rel_low, (orig_path, rel_orig, nome_arq, tam_orig, mtime_orig) in mapa_origem.items():
            dest_path = os.path.join(self.DESTINO_PADRAO, rel_orig)

            if nome_arq in self.ARQUIVOS_PRESERVAR and rel_low in mapa_destino:
                ignorados += 1
                continue

            info_dest = mapa_destino.get(rel_low)
            if info_dest is not None:
                _, _, _, tam_dest, mtime_dest = info_dest
                if tam_orig == tam_dest and abs(mtime_orig - mtime_dest) <= 2.0:
                    ignorados += 1
                    continue

            pastas_criar.add(os.path.dirname(dest_path))
            arquivos_para_copiar.append((orig_path, dest_path, rel_orig, nome_arq))

        # Cria toda a árvore de diretórios antes de disparar as threads
        for p in pastas_criar:
            os.makedirs(p, exist_ok=True)

        total_origem = len(mapa_origem)
        total_copiar = len(arquivos_para_copiar)
        self.registrar_log(
            f"Análise concluída: {total_origem} arquivos verificados | "
            f"{total_copiar} para baixar/atualizar | {ignorados} já idênticos."
        )

        # 3. Cópia Paralela Multi-Thread (8 conexões simultâneas)
        copiados = 0
        if total_copiar > 0:
            def _tarefa_copia(item):
                o_p, d_p, r_o, n_a = item
                shutil.copy2(o_p, d_p)
                return r_o, n_a

            try:
                with ThreadPoolExecutor(max_workers=self.MAX_THREADS_COPIA) as pool:
                    futuros = [pool.submit(_tarefa_copia, item) for item in arquivos_para_copiar]
                    for idx, fut in enumerate(as_completed(futuros), start=1):
                        rel_copiado, nome_curto = fut.result()
                        copiados += 1
                        if idx % 10 == 0 or idx == total_copiar or total_copiar <= 50:
                            perc = 18.0 + ((idx / total_copiar) * 72.0)
                            self.atualizar_progresso(
                                perc, f"Baixando em alta velocidade ({idx}/{total_copiar}): {nome_curto}"
                            )
                        if total_copiar <= 250 or idx % 25 == 0 or idx == total_copiar:
                            self.registrar_log(f"[ATUALIZADO] {rel_copiado}")
            except PermissionError as e:
                self.registrar_log(f"ERRO DE PERMISSÃO: {e}")
                msg_aberto = (
                    "Não foi possível substituir os arquivos porque o Proton ERP está aberto neste computador.\n\n"
                    "Feche o Proton ERP e execute o instalador novamente."
                )
                self.root.after(0, lambda: self._habilitar_saida_erro(msg_aberto))
                return
            except Exception as e:
                self.registrar_log(f"ERRO NA CÓPIA: {e}")
                self.root.after(0, lambda: self._habilitar_saida_erro(f"Falha durante a cópia dos arquivos:\n{e}"))
                return
        else:
            self.atualizar_progresso(90, "Todos os arquivos locais já estão 100% atualizados!")

        # 4. Remove arquivos obsoletos que saíram da versão nova
        self.atualizar_progresso(93, "Limpando arquivos antigos obsoletos...")
        removidos = 0
        preservar_low = {a.lower() for a in self.ARQUIVOS_PRESERVAR}
        for rel_dest_low, (caminho_d, rel_d, nome_d, _, _) in mapa_destino.items():
            if nome_d.lower() in preservar_low:
                continue
            if rel_dest_low not in mapa_origem:
                try:
                    os.remove(caminho_d)
                    removidos += 1
                    self.registrar_log(f"[REMOVIDO OBSOLETO] {rel_d}")
                except OSError:
                    pass

        # Limpa flag de update pendente caso exista
        flag_upd = os.path.join(self.DESTINO_PADRAO, "update_pendente.flag")
        if os.path.exists(flag_upd):
            try:
                os.remove(flag_upd)
            except OSError:
                pass

        # Guarda cópia local do próprio instalador
        self._copiar_proprio_instalador_para_local()

        # 5. Cria atalho local (apontando para C:\Proton_ERP\Proton.exe!)
        if self.var_criar_atalho.get() and os.path.exists(exe_local):
            self.atualizar_progresso(97, "Configurando atalho local na Área de Trabalho...")
            self._criar_atalho_desktop_local(exe_local)

        duracao = (datetime.now() - inicio_t).total_seconds()
        self.atualizar_progresso(100, f"Concluído em {duracao:.1f}s! Sistema pronto no disco C:\\.")
        self.registrar_log(
            f"Finalizado em {duracao:.1f}s -> Atualizados: {copiados} | Já iguais: {ignorados} | Removidos: {removidos}"
        )

        self.root.after(200, lambda: self._perguntar_iniciar(exe_local))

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

        if self.modo_automatico:
            self._abrir_proton_direto()
            return

        deseja_abrir = messagebox.askyesno(
            "Instalação Concluída",
            "O Proton ERP foi instalado/atualizado localmente em C:\\Proton_ERP com sucesso!\n\n"
            "Deseja iniciar o programa agora?",
            parent=self.root,
        )
        if deseja_abrir:
            self._abrir_proton_direto()


if __name__ == "__main__":
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("GLAutomacoes.ProtonERP.Installer.1.1")
        except Exception:
            pass
    modo_auto = "--auto" in sys.argv
    janela = tk.Tk()
    app = InstaladorProtonApp(janela, modo_automatico=modo_auto)
    janela.mainloop()
