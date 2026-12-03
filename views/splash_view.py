import os
import shutil
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from util.caminhos import caminho_recurso, caminho_gravavel
from util.database import DatabaseConnection
from util.atualizador import GerenciadorAtualizacao


class SplashView:
    VERSAO_ATUAL = f"v{GerenciadorAtualizacao.VERSAO_SISTEMA}"

    def __init__(self, root: tk.Tk, ao_concluir_callback):
        self.root = root
        self.ao_concluir_callback = ao_concluir_callback

        # Esconde a janela principal enquanto o Splash roda
        self.root.withdraw()

        self.splash = tk.Toplevel(self.root)
        self.splash.overrideredirect(True)
        self.splash.configure(bg='#0b0e14')

        largura, altura = 520, 310
        x = (self.splash.winfo_screenwidth() // 2) - (largura // 2)
        y = (self.splash.winfo_screenheight() // 2) - (altura // 2)
        self.splash.geometry(f'{largura}x{altura}+{x}+{y}')
        self.splash.lift()
        self.splash.attributes('-topmost', True)

        self.var_status = tk.StringVar(value='Inicializando módulos do Proton ERP...')
        self.var_progresso = tk.DoubleVar(value=5)

        self._construir_interface()
        self.splash.after(200, self._etapa_0_verificar_update_agendado)

    def _construir_interface(self):
        borda = tk.Frame(self.splash, bg='#0b0e14', highlightbackground='#1f2937', highlightthickness=2)
        borda.pack(fill='both', expand=True)

        caminho_icone = caminho_recurso(os.path.join('images', 'icone.png'))
        if os.path.exists(caminho_icone):
            try:
                self.img_logo = tk.PhotoImage(file=caminho_icone).subsample(3, 3)
                tk.Label(borda, image=self.img_logo, bg='#0b0e14').pack(pady=(24, 6))
            except Exception:
                tk.Label(borda, text='⚡', font=('Segoe UI', 28), bg='#0b0e14', fg='#0d6efd').pack(pady=(20, 4))
        else:
            tk.Label(borda, text='⚡', font=('Segoe UI', 28), bg='#0b0e14', fg='#0d6efd').pack(pady=(20, 4))

        tk.Label(
            borda, text='PROTON ERP',
            font=('Segoe UI', 22, 'bold'), bg='#0b0e14', fg='#ffffff'
        ).pack()

        tk.Label(
            borda, text=f'Cloud & Infrastructure Management  •  {self.VERSAO_ATUAL}',
            font=('Segoe UI', 9), bg='#0b0e14', fg='#9ca3af'
        ).pack(pady=(2, 22))

        estilo = ttk.Style()
        estilo.configure(
            'Splash.Horizontal.TProgressbar',
            troughcolor='#1e2229',
            background='#0d6efd',
            thickness=8
        )

        self.barra = ttk.Progressbar(
            borda,
            style='Splash.Horizontal.TProgressbar',
            orient='horizontal',
            mode='determinate',
            maximum=100,
            variable=self.var_progresso
        )
        self.barra.pack(fill='x', padx=45, pady=(0, 12))

        tk.Label(
            borda, textvariable=self.var_status,
            font=('Segoe UI', 9), bg='#0b0e14', fg='#d1d5db'
        ).pack()

    def _atualizar(self, percentual: float, mensagem: str):
        self.var_progresso.set(percentual)
        self.var_status.set(mensagem)
        self.splash.update_idletasks()

    # ---------------------------------------------------------
    # ETAPA 0: SE HOUVER ATUALIZAÇÃO AGENDADA NO LOGIN ANTERIOR
    # ---------------------------------------------------------
    def _etapa_0_verificar_update_agendado(self):
        arq_flag = caminho_gravavel("update_pendente.flag")
        if os.path.exists(arq_flag):
            self._atualizar(15, "Aplicando atualização agendada do Proton ERP...")
            try:
                os.remove(arq_flag)
            except OSError:
                pass

            candidatos = [
                caminho_gravavel("Instalador_Proton.exe"),
                r"C:\Proton_ERP\Instalador_Proton.exe",
                GerenciadorAtualizacao.INSTALADOR_REDE,
            ]
            for exe in candidatos:
                if os.path.exists(exe):
                    try:
                        subprocess.Popen([exe, "--auto"], cwd=os.path.dirname(exe))
                        self.root.destroy()
                        return
                    except Exception:
                        continue

        self.splash.after(150, self._etapa_1_arquivos)

    def _etapa_1_arquivos(self):
        self._atualizar(30, 'Verificando integridade dos arquivos e dependências...')

        dependencias_ok = True
        faltando = []

        for mod in ('psycopg2', 'bcrypt', 'ttkthemes'):
            try:
                __import__(mod)
            except ImportError:
                dependencias_ok = False
                faltando.append(f'Biblioteca: {mod}')

        if not dependencias_ok:
            self.splash.attributes('-topmost', False)
            messagebox.showerror(
                'Erro de Integridade',
                'Arquivos essenciais da instalação estão ausentes ou corrompidos:\n\n'
                + '\n'.join(faltando)
                + '\n\nExecute o Instalador_Proton.exe para sincronizar.',
                parent=self.splash
            )
            self.root.destroy()
            return

        self.splash.after(200, self._etapa_2_config_banco)

    def _etapa_2_config_banco(self):
        self._atualizar(58, 'Verificando parâmetros de conexão com PostgreSQL...')

        arq_cfg = caminho_gravavel('config_banco.properties')

        # Se for nova pasta/build sem config_banco.properties local, tenta importar automaticamente da pasta Atual da rede!
        if not os.path.exists(arq_cfg):
            cfg_rede = os.path.join(GerenciadorAtualizacao.PASTA_REDE_ATUAL, 'config_banco.properties')
            try:
                if os.path.exists(cfg_rede):
                    shutil.copy2(cfg_rede, arq_cfg)
            except Exception:
                pass

        params = DatabaseConnection.carregar_parametros()

        if not os.path.exists(arq_cfg) or not params.get('senha_db'):
            self._solicitar_configuracao_banco(
                'Configuração Inicial Necessária',
                'Os dados de conexão com o banco ainda não foram configurados nesta máquina.\n\n'
                'Configure o IP e a senha do servidor PostgreSQL a seguir.'
            )
            return

        self.splash.after(200, self._etapa_3_testar_banco)

    def _etapa_3_testar_banco(self):
        params = DatabaseConnection.carregar_parametros()
        ip = params.get('ip_servidor', 'localhost')
        self._atualizar(85, f'Conectando ao banco PostgreSQL ({ip})...')

        ok, msg = DatabaseConnection.testar_conexao(
            params['ip_servidor'],
            params['porta_db'],
            params['nome_banco'],
            params['usuario_db'],
            params['senha_db']
        )

        if not ok:
            self._solicitar_configuracao_banco(
                'Falha de Conexão com o Banco',
                f'{msg}\n\nDeseja abrir a configuração do banco de dados agora?'
            )
            return

        self._atualizar(100, 'Ambiente validado! Abrindo autenticação...')
        self.splash.after(250, self._finalizar_com_sucesso)

    def _solicitar_configuracao_banco(self, titulo: str, mensagem: str):
        self.splash.attributes('-topmost', False)

        if 'Deseja abrir' in mensagem:
            abrir = messagebox.askyesno(titulo, mensagem, parent=self.splash)
            if not abrir:
                self.root.destroy()
                return
        else:
            messagebox.showinfo(titulo, mensagem, parent=self.splash)

        from views.form_config_banco_view import FormConfigBancoView
        tela_cfg = FormConfigBancoView(self.splash)
        self.splash.wait_window(tela_cfg.janela)

        if not self.splash.winfo_exists():
            return

        self.splash.attributes('-topmost', True)
        self.splash.after(150, self._etapa_3_testar_banco)

    def _finalizar_com_sucesso(self):
        self.splash.destroy()
        self.root.deiconify()
        self.ao_concluir_callback()
