import tkinter as tk
from tkinter import ttk

_INSTALADO_ROOTS = set()


def _obter_estado_widget(widget) -> str:
    try:
        estado = str(widget.cget("state")).lower().strip()
        if estado:
            return estado
    except Exception:
        pass
    try:
        if hasattr(widget, "state") and callable(widget.state):
            estados_ttk = widget.state()
            if "disabled" in estados_ttk:
                return "disabled"
            if "readonly" in estados_ttk:
                return "readonly"
    except Exception:
        pass
    return "normal"


def _eh_campo_senha_mascarado(widget) -> bool:
    try:
        mostrar = str(widget.cget("show") or "")
        return mostrar != ""
    except Exception:
        return False


def _capturar_selecao_entry(widget):
    """
    Retorna (possui_selecao, ini, fim, texto_selecionado) para tk.Entry, ttk.Entry e ttk.Combobox.
    """
    try:
        tem_sel = False
        if hasattr(widget, "selection_present"):
            tem_sel = bool(widget.selection_present())
        elif hasattr(widget, "select_present"):
            tem_sel = bool(widget.select_present())

        if tem_sel:
            ini = int(widget.index("sel.first"))
            fim = int(widget.index("sel.last"))
            texto_total = str(widget.get())
            return True, ini, fim, texto_total[ini:fim]
    except Exception:
        pass
    return False, None, None, ""


def _gravar_clipboard(root: tk.Misc, texto: str):
    if texto is None:
        return
    try:
        janela_raiz = root._root()
    except Exception:
        janela_raiz = root
    janela_raiz.clipboard_clear()
    janela_raiz.clipboard_append(str(texto))
    janela_raiz.update_idletasks()


def ativar_menu_contexto_global(root: tk.Misc):
    """
    Ativa globalmente (uma única vez na raiz Tk) as funções de Recortar, Copiar,
    Colar e Selecionar Tudo para todos os campos de texto (Entry, TEntry, TCombobox, Text)
    e também cópia rápida de célula/linha em todas as tabelas (Treeview).

    Nota arquitetural: Os widgets tk.Menu são recriados automaticamente caso a tela de
    Login/Logoff execute `for widget in root.winfo_children(): widget.destroy()`.
    """
    try:
        raiz = root._root()
    except Exception:
        raiz = root

    id_raiz = str(raiz)
    if id_raiz in _INSTALADO_ROOTS:
        return
    _INSTALADO_ROOTS.add(id_raiz)

    contexto = {
        "widget": None,
        "tem_sel": False,
        "sel_ini": None,
        "sel_fim": None,
        "texto_sel": "",
        "texto_completo": "",
        "editavel": True,
        "celula_tree": "",
        "linha_tree": "",
        "menu_input": None,
        "menu_tree": None,
    }

    # ---------------------------------------------------------
    # AÇÕES EM CAMPOS DE TEXTO (Entry / TEntry / TCombobox / Text)
    # ---------------------------------------------------------
    def acao_copiar():
        w = contexto["widget"]
        if w is None or _eh_campo_senha_mascarado(w):
            return

        if isinstance(w, tk.Text):
            try:
                txt = w.get("sel.first", "sel.last")
            except tk.TclError:
                txt = w.get("1.0", "end-1c")
            if txt:
                _gravar_clipboard(raiz, txt)
            return

        texto = contexto["texto_sel"] if contexto["tem_sel"] else contexto["texto_completo"]
        if not texto:
            try:
                texto = w.get()
            except Exception:
                texto = ""
        if texto:
            _gravar_clipboard(raiz, texto)

    def acao_recortar():
        w = contexto["widget"]
        if w is None or not contexto["editavel"] or _eh_campo_senha_mascarado(w):
            return

        if isinstance(w, tk.Text):
            try:
                txt = w.get("sel.first", "sel.last")
                _gravar_clipboard(raiz, txt)
                w.delete("sel.first", "sel.last")
            except tk.TclError:
                txt = w.get("1.0", "end-1c")
                if txt:
                    _gravar_clipboard(raiz, txt)
                    w.delete("1.0", "end")
            return

        try:
            w.focus_set()
            if contexto["tem_sel"] and contexto["sel_ini"] is not None and contexto["sel_fim"] is not None:
                _gravar_clipboard(raiz, contexto["texto_sel"])
                w.delete(contexto["sel_ini"], contexto["sel_fim"])
            else:
                txt_total = w.get()
                if txt_total:
                    _gravar_clipboard(raiz, txt_total)
                    w.delete(0, "end")
            w.event_generate("<KeyRelease>")
        except Exception:
            pass

    def acao_colar():
        w = contexto["widget"]
        if w is None or not contexto["editavel"]:
            return

        try:
            texto_clip = raiz.clipboard_get()
        except tk.TclError:
            return

        if not texto_clip:
            return

        if isinstance(w, tk.Text):
            try:
                w.focus_set()
                try:
                    w.delete("sel.first", "sel.last")
                except tk.TclError:
                    pass
                w.insert("insert", texto_clip)
            except Exception:
                pass
            return

        try:
            # Foca primeiro (limpa placeholders de pesquisa automaticamente via <FocusIn>)
            w.focus_set()
            raiz.update_idletasks()

            tem_sel_agora, ini_ag, fim_ag, _ = _capturar_selecao_entry(w)
            if tem_sel_agora and ini_ag is not None and fim_ag is not None:
                w.delete(ini_ag, fim_ag)
            elif contexto["tem_sel"] and contexto["sel_ini"] is not None and contexto["sel_fim"] is not None:
                try:
                    atual = w.get()
                    if atual[contexto["sel_ini"]:contexto["sel_fim"]] == contexto["texto_sel"]:
                        w.delete(contexto["sel_ini"], contexto["sel_fim"])
                except Exception:
                    pass

            # Em campos de linha única, higieniza quebras de linha vindas de planilhas/e-mails
            texto_limpo = str(texto_clip).replace("\r\n", " ").replace("\n", " ").replace("\t", " ").strip()
            w.insert(tk.INSERT, texto_limpo)
            w.event_generate("<KeyRelease>")
        except Exception:
            pass

    def acao_selecionar_tudo():
        w = contexto["widget"]
        if w is None:
            return
        try:
            w.focus_set()
            if isinstance(w, tk.Text):
                w.tag_add("sel", "1.0", "end-1c")
            elif hasattr(w, "selection_range"):
                w.selection_range(0, "end")
                w.icursor("end")
            elif hasattr(w, "select_range"):
                w.select_range(0, "end")
                w.icursor("end")
        except Exception:
            pass

    def _obter_menu_input() -> tk.Menu:
        """Retorna o menu de campos de texto, recriando-o se tiver sido destruído no Login/Logoff."""
        m = contexto["menu_input"]
        try:
            if m is not None and m.winfo_exists():
                return m
        except Exception:
            pass

        m = tk.Menu(raiz, tearoff=0, font=("Segoe UI", 9))
        m.add_command(label="✂  Recortar          (Ctrl+X)", command=acao_recortar)
        m.add_command(label="📋 Copiar             (Ctrl+C)", command=acao_copiar)
        m.add_command(label="📥 Colar              (Ctrl+V)", command=acao_colar)
        m.add_separator()
        m.add_command(label="🔘 Selecionar Tudo (Ctrl+A)", command=acao_selecionar_tudo)
        contexto["menu_input"] = m
        return m

    # ---------------------------------------------------------
    # AÇÕES EM TABELAS (ttk.Treeview) — COPIAR CÉLULA OU LINHA
    # ---------------------------------------------------------
    def acao_copiar_celula_tree():
        if contexto["celula_tree"]:
            _gravar_clipboard(raiz, contexto["celula_tree"])

    def acao_copiar_linha_tree():
        if contexto["linha_tree"]:
            _gravar_clipboard(raiz, contexto["linha_tree"])

    def _obter_menu_tree() -> tk.Menu:
        """Retorna o menu de tabelas, recriando-o se tiver sido destruído no Login/Logoff."""
        m = contexto["menu_tree"]
        try:
            if m is not None and m.winfo_exists():
                return m
        except Exception:
            pass

        m = tk.Menu(raiz, tearoff=0, font=("Segoe UI", 9))
        m.add_command(label="📋 Copiar valor da célula", command=acao_copiar_celula_tree)
        m.add_command(label="📄 Copiar linha inteira", command=acao_copiar_linha_tree)
        contexto["menu_tree"] = m
        return m

    # ---------------------------------------------------------
    # HANDLERS DE CLIQUE DIREITO (<Button-3>)
    # ---------------------------------------------------------
    def abrir_menu_input(event):
        w = event.widget
        contexto["widget"] = w

        estado = _obter_estado_widget(w)
        mascarado = _eh_campo_senha_mascarado(w)

        eh_combo_readonly = isinstance(w, ttk.Combobox) and estado == "readonly"
        editavel = (estado == "normal") and not eh_combo_readonly
        contexto["editavel"] = editavel

        if isinstance(w, tk.Text):
            contexto["tem_sel"] = False
            contexto["texto_sel"] = ""
            try:
                contexto["texto_completo"] = w.get("1.0", "end-1c")
            except Exception:
                contexto["texto_completo"] = ""
        else:
            tem_sel, ini, fim, txt_sel = _capturar_selecao_entry(w)
            contexto["tem_sel"] = tem_sel
            contexto["sel_ini"] = ini
            contexto["sel_fim"] = fim
            contexto["texto_sel"] = txt_sel
            try:
                contexto["texto_completo"] = str(w.get())
            except Exception:
                contexto["texto_completo"] = ""

        tem_clipboard = False
        try:
            tem_clipboard = bool(raiz.clipboard_get())
        except Exception:
            tem_clipboard = False

        tem_conteudo = bool(contexto["texto_sel"] or contexto["texto_completo"])

        menu_in = _obter_menu_input()
        menu_in.entryconfig(0, state="normal" if (editavel and tem_conteudo and not mascarado) else "disabled")
        menu_in.entryconfig(1, state="normal" if (tem_conteudo and not mascarado) else "disabled")
        menu_in.entryconfig(2, state="normal" if (editavel and tem_clipboard) else "disabled")
        menu_in.entryconfig(4, state="normal" if tem_conteudo else "disabled")

        if estado != "disabled" and not contexto["tem_sel"]:
            try:
                w.focus_set()
            except Exception:
                pass

        try:
            menu_in.tk_popup(event.x_root, event.y_root)
        finally:
            menu_in.grab_release()
        return "break"

    def abrir_menu_treeview(event):
        tree = event.widget
        if not isinstance(tree, ttk.Treeview):
            return

        iid = tree.identify_row(event.y)
        col_id = tree.identify_column(event.x)
        if not iid:
            return

        tree.selection_set(iid)
        tree.focus(iid)

        valores = tree.item(iid).get("values", [])
        if not valores:
            return

        valor_celula = ""
        try:
            num_col_visual = int(str(col_id).replace("#", "")) - 1
            cols_todas = list(tree["columns"])
            disp_cols = tree["displaycolumns"]
            if disp_cols == ("#all",) or disp_cols == "#all":
                idx_real = num_col_visual
            else:
                col_nome = disp_cols[num_col_visual]
                idx_real = cols_todas.index(col_nome)

            if 0 <= idx_real < len(valores):
                valor_celula = str(valores[idx_real])
        except Exception:
            valor_celula = str(valores[0]) if valores else ""

        try:
            cols_todas = list(tree["columns"])
            disp_cols = tree["displaycolumns"]
            if disp_cols == ("#all",) or disp_cols == "#all":
                valores_visiveis = [str(v) for v in valores]
            else:
                valores_visiveis = [
                    str(valores[cols_todas.index(c)])
                    for c in disp_cols
                    if c in cols_todas and cols_todas.index(c) < len(valores)
                ]
        except Exception:
            valores_visiveis = [str(v) for v in valores]

        contexto["celula_tree"] = valor_celula
        contexto["linha_tree"] = " | ".join(valores_visiveis)

        menu_tr = _obter_menu_tree()
        resumo = valor_celula if len(valor_celula) <= 32 else (valor_celula[:29] + "...")
        if valor_celula:
            menu_tr.entryconfig(0, label=f'📋 Copiar célula: "{resumo}"', state="normal")
        else:
            menu_tr.entryconfig(0, label="📋 Copiar célula (vazia)", state="disabled")

        menu_tr.entryconfig(1, state="normal" if contexto["linha_tree"] else "disabled")

        try:
            menu_tr.tk_popup(event.x_root, event.y_root)
        finally:
            menu_tr.grab_release()
        return "break"

    def atalho_ctrl_c_treeview(event):
        tree = event.widget
        if not isinstance(tree, ttk.Treeview):
            return
        sel = tree.selection()
        if not sel:
            return
        valores = tree.item(sel[0]).get("values", [])
        if valores:
            _gravar_clipboard(raiz, " | ".join(str(v) for v in valores))
        return "break"

    def atalho_selecionar_tudo(event):
        w = event.widget
        try:
            if isinstance(w, tk.Text):
                w.tag_add("sel", "1.0", "end-1c")
            elif hasattr(w, "selection_range"):
                w.selection_range(0, "end")
                w.icursor("end")
            elif hasattr(w, "select_range"):
                w.select_range(0, "end")
                w.icursor("end")
            return "break"
        except Exception:
            pass

    def normalizar_atalhos_capslock(acao_virtual: str):
        def _handler(event):
            try:
                event.widget.event_generate(acao_virtual)
                return "break"
            except Exception:
                pass
        return _handler

    # Registra clique direito e atalhos de teclado em todas as classes de entrada e tabelas
    for classe_input in ("Entry", "TEntry", "TCombobox", "Text"):
        raiz.bind_class(classe_input, "<Button-3>", abrir_menu_input)
        raiz.bind_class(classe_input, "<Control-a>", atalho_selecionar_tudo)
        raiz.bind_class(classe_input, "<Control-A>", atalho_selecionar_tudo)
        raiz.bind_class(classe_input, "<Control-C>", normalizar_atalhos_capslock("<<Copy>>"))
        raiz.bind_class(classe_input, "<Control-V>", normalizar_atalhos_capslock("<<Paste>>"))
        raiz.bind_class(classe_input, "<Control-X>", normalizar_atalhos_capslock("<<Cut>>"))

    raiz.bind_class("Treeview", "<Button-3>", abrir_menu_treeview)
    raiz.bind_class("Treeview", "<Control-c>", atalho_ctrl_c_treeview)
    raiz.bind_class("Treeview", "<Control-C>", atalho_ctrl_c_treeview)
