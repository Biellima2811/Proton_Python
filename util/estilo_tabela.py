from tkinter import ttk

_ZEBRADO_ATIVO = False


def ativar_zebrado_global(style: ttk.Style, cor_par='#ffffff', cor_impar='#eef2f7'):
    """
    Aplica estilo visual padronizado e cores alternadas (zebra striping)
    automaticamente em todas as tabelas ttk.Treeview do sistema.
    """
    global _ZEBRADO_ATIVO

    # Ajusta altura das linhas, fonte e cor de seleção compatível com o tema 'vista'
    style.configure('Treeview', rowheight=26, font=('Segoe UI', 10))
    style.configure('Treeview.Heading', font=('Segoe UI', 10, 'bold'))
    style.map(
        'Treeview',
        background=[('selected', '#0d6efd')],
        foreground=[('selected', '#ffffff')]
    )

    if _ZEBRADO_ATIVO:
        return

    insert_original = ttk.Treeview.insert
    delete_original = ttk.Treeview.delete

    def _repintar_linhas(tree):
        tree._zebra_agendado = False
        try:
            if not tree.winfo_exists():
                return
            if not getattr(tree, '_zebra_tags_configuradas', False):
                tree.tag_configure('linha_par', background=cor_par)
                tree.tag_configure('linha_impar', background=cor_impar)
                tree._zebra_tags_configuradas = True

            for idx, item_id in enumerate(tree.get_children('')):
                tag = 'linha_par' if idx % 2 == 0 else 'linha_impar'
                tree.item(item_id, tags=(tag,))
        except Exception:
            pass

    def _agendar_repintura(tree):
        if not getattr(tree, '_zebra_agendado', False):
            tree._zebra_agendado = True
            tree.after_idle(lambda: _repintar_linhas(tree))

    def insert_zebrado(self, parent, index, iid=None, **kw):
        item = insert_original(self, parent, index, iid=iid, **kw)
        _agendar_repintura(self)
        return item

    def delete_zebrado(self, *items):
        resultado = delete_original(self, *items)
        _agendar_repintura(self)
        return resultado

    ttk.Treeview.insert = insert_zebrado
    ttk.Treeview.delete = delete_zebrado
    _ZEBRADO_ATIVO = True