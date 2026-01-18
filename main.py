import flet as ft
import sqlite3

def main(page: ft.Page):
    # --- Configurações Gerais ---
    page.title = "BootStore Elite DB"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.spacing = 0
    page.bgcolor = "#0f0c29"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    
    carrinho = []

    # --- BANCO DE DADOS (SQLite) ---
    def inicializar_banco():
        con = sqlite3.connect("dados.db", check_same_thread=False)
        cur = con.cursor()
        
        # Cria tabelas se não existirem
        cur.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT NOT NULL,
                senha TEXT NOT NULL
            )
        """)
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                preco REAL NOT NULL,
                icone TEXT NOT NULL,
                cor TEXT NOT NULL
            )
        """)
        
        # Popula dados iniciais
        cur.execute("SELECT count(*) FROM usuarios")
        if cur.fetchone()[0] == 0:
            print("Criando dados iniciais...")
            cur.execute("INSERT INTO usuarios (login, senha) VALUES ('admin', '1234')")
            cur.execute("INSERT INTO usuarios (login, senha) VALUES ('diego', 'kali')")
            
            lista_produtos = [
                ('Pen Drive Kali', 85.00, 'usb', 'cyan'),
                ('Consultoria', 200.00, 'security', 'orange'),
                ('Curso Python', 50.00, 'code', 'yellow'),
                ('VPN Privada', 25.00, 'lock', 'red'),
                ('Hacking Wifi', 120.00, 'wifi', 'blue')
            ]
            cur.executemany("INSERT INTO produtos (nome, preco, icone, cor) VALUES (?, ?, ?, ?)", lista_produtos)
            con.commit()
        
        return con

    db = inicializar_banco()

    # --- Visual ---
    def criar_fundo():
        return ft.Container(
            expand=True,
            gradient=ft.LinearGradient(
                begin=ft.Alignment(-1, -1), end=ft.Alignment(1, 1),
                colors=["#0f0c29", "#302b63", "#24243e"]
            )
        )

    # --- TELA 3: PAGAMENTO ---
    def abrir_pagamento(e):
        page.clean()
        page.scroll = "auto"
        
        total = sum(item['preco'] for item in carrinho)
        
        tela_pix = ft.Container(
            content=ft.Column([
                ft.Icon("qr_code_2", size=100, color="#00ff00"),
                ft.Text("Chave PIX:", color="white70"),
                ft.Container(
                    content=ft.TextField(value="000.111.222-33", read_only=True, text_align="center", border_color="#00ff00", text_size=12),
                    bgcolor="black", border_radius=10, padding=5
                )
            ], horizontal_alignment="center", spacing=10), visible=True
        )

        btn_pix = ft.Container(content=ft.Text("PIX", color="black", weight="bold"), padding=10, bgcolor="#00ff00", border_radius=5)
        
        card_pagamento = ft.Container(
            content=ft.Column([
                ft.Row([btn_pix], alignment="center"),
                ft.Divider(color="white24"), 
                tela_pix
            ]),
            width=350, bgcolor="#1a1a2e", border=ft.border.all(1, "#00ff00"), border_radius=20, padding=20
        )

        # --- CORREÇÃO DEFINITIVA DO BOTÃO VOLTAR ---
        # Substituímos IconButton por um Container clicável.
        # Funciona em QUALQUER versão do Flet.
        btn_voltar = ft.Container(
            content=ft.Icon("arrow_back", color="white", size=30),
            padding=10,
            on_click=lambda e: abrir_loja()
        )

        layout = ft.Container(
            content=ft.Column([
                ft.Row([btn_voltar, ft.Text("Voltar", size=16)], alignment="start"),
                ft.Text(f"Total: R$ {total:.2f}", size=24, weight="bold", color="#00ff00"),
                ft.Container(height=10),
                card_pagamento,
                ft.Container(height=20),
                ft.ElevatedButton("CONFIRMAR PAGAMENTO", color="black", bgcolor="#00ff00", width=300, height=50, on_click=lambda e: finalizar_compra(page))
            ], horizontal_alignment="center"),
            alignment=ft.Alignment(0, 0),
            expand=True
        )

        page.add(ft.Stack([criar_fundo(), layout], expand=True))

    def finalizar_compra(page):
        page.snack_bar = ft.SnackBar(ft.Text("Compra Registrada!"), bgcolor="green")
        page.snack_bar.open = True
        page.update()
        import time
        time.sleep(1.5)
        carrinho.clear()
        abrir_loja()

    # --- TELA 2: LOJA (Do Banco de Dados) ---
    def abrir_loja():
        page.clean()
        page.scroll = "auto"
        
        cur = db.cursor()
        cur.execute("SELECT nome, preco, icone, cor FROM produtos")
        produtos_db = cur.fetchall()

        def criar_card(nome, preco, icone, cor):
            return ft.Container(
                content=ft.Column([
                    ft.Icon(icone, size=40, color=cor),
                    ft.Text(nome, weight="bold", text_align="center", size=14),
                    ft.Text(f"R$ {preco:.2f}", color="#00ff00"),
                    ft.ElevatedButton("ADD +", color="white", bgcolor="#302b63", on_click=lambda e: add_item(nome, preco))
                ], horizontal_alignment="center", spacing=5),
                bgcolor="#33ffffff", 
                border=ft.border.all(1, "white12"), border_radius=15, padding=15, width=150, height=210
            )

        def add_item(nome, preco):
            carrinho.append({"nome": nome, "preco": preco})
            page.snack_bar = ft.SnackBar(ft.Text(f"{nome} adicionado!"), bgcolor="green")
            page.snack_bar.open = True
            page.update()

        page.floating_action_button = ft.FloatingActionButton(
            content=ft.Icon("shopping_cart", color="black"),
            bgcolor="#00ff00",
            on_click=abrir_pagamento
        )

        lista_cards = []
        for p in produtos_db:
            lista_cards.append(criar_card(p[0], p[1], p[2], p[3]))

        grade_produtos = ft.Row(
            lista_cards,
            alignment="center", wrap=True, spacing=15
        )

        layout = ft.Column([
            ft.Container(height=30),
            ft.Text("BootStore DB", size=30, weight="bold", font_family="monospace"),
            ft.Divider(color="white12"),
            grade_produtos,
            ft.Container(height=100)
        ], horizontal_alignment="center")

        container_loja = ft.Container(
            content=layout,
            alignment=ft.Alignment(0, -1),
            expand=True
        )

        page.add(ft.Stack([criar_fundo(), container_loja], expand=True))

    # --- TELA 1: LOGIN (Verifica Banco) ---
    def montar_login():
        page.clean()
        page.floating_action_button = None
        page.scroll = None 
        
        user_input = ft.TextField(label="Usuário", border_color="#00ff00", prefix_icon="person")
        pass_input = ft.TextField(label="Senha", password=True, border_color="#00ff00", prefix_icon="lock")
        msg_erro = ft.Text("", color="red")

        def verificar_login(e):
            cur = db.cursor()
            cur.execute("SELECT * FROM usuarios WHERE login=? AND senha=?", (user_input.value, pass_input.value))
            if cur.fetchone():
                abrir_loja()
            else:
                msg_erro.value = "Acesso Negado!"
                page.update()

        card_login = ft.Container(
            content=ft.Column([
                ft.Icon("fingerprint", size=80, color="#00ff00"),
                ft.Text("SYSTEM ACCESS", weight="bold", size=22, color="#00ff00"),
                user_input,
                pass_input,
                msg_erro,
                ft.ElevatedButton("ENTRAR", color="black", bgcolor="#00ff00", width=280, height=50, on_click=verificar_login),
                ft.Text("Login: admin / 1234", size=12, color="white54")
            ], horizontal_alignment="center", spacing=20),
            padding=40, width=340, bgcolor="#1a1a2e", border=ft.border.all(1, "#00ff00"), border_radius=20,
            shadow=ft.BoxShadow(blur_radius=50, color="#00ff00")
        )

        layout = ft.Stack([
            criar_fundo(), 
            ft.Container(content=card_login, alignment=ft.Alignment(0, 0), expand=True)
        ], expand=True)

        page.add(layout)

    montar_login()

ft.app(target=main, view=ft.AppView.WEB_BROWSER)
