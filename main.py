import random
import flet as ft

def main(page: ft.Page):
    page.title = "Morpion Pro"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0F172A"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.padding = 20

    grille = [""] * 9
    joueur_actuel = "X"
    jeu_actif = True
    mode_ia = True
    niveau_ia = "moyen"
    scores = {"X": 0, "O": 0, "Nul": 0}

    combinaisons = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]

    statut_texte = ft.Text(
        "À toi de jouer (X)",
        size=22,
        weight=ft.FontWeight.BOLD,
        color="#38BDF8"
    )

    score_x_txt = ft.Text("0", size=24, weight=ft.FontWeight.BOLD, color="#38BDF8")
    score_nul_txt = ft.Text("0", size=24, weight=ft.FontWeight.BOLD, color="#94A3B8")
    score_o_txt = ft.Text("0", size=24, weight=ft.FontWeight.BOLD, color="#F43F5E")

    def verifier_gagnant(g):
        for a, b, c in combinaisons:
            if g[a] and g[a] == g[b] == g[c]:
                return g[a], (a, b, c)
        if "" not in g:
            return "Nul", ()
        return None, ()

    def minimax(g, profondeur, est_max):
        gagnant, _ = verifier_gagnant(g)
        if gagnant == "O":
            return 10 - profondeur
        if gagnant == "X":
            return profondeur - 10
        if gagnant == "Nul":
            return 0

        if est_max:
            meilleur = -100
            for i in range(9):
                if g[i] == "":
                    g[i] = "O"
                    meilleur = max(meilleur, minimax(g, profondeur + 1, False))
                    g[i] = ""
            return meilleur
        else:
            meilleur = 100
            for i in range(9):
                if g[i] == "":
                    g[i] = "X"
                    meilleur = min(meilleur, minimax(g, profondeur + 1, True))
                    g[i] = ""
            return meilleur

    def meilleur_coup_ia():
        cases_vides = [i for i, v in enumerate(grille) if v == ""]
        if not cases_vides:
            return -1

        probabilites = {"facile": 0.3, "moyen": 0.7, "imbattable": 1.0}
        if random.random() > probabilites[niveau_ia]:
            return random.choice(cases_vides)

        if grille.count("") == 9:
            return random.choice([0, 2, 4, 6, 8])

        meilleur_score = -100
        coup = -1
        for i in cases_vides:
            grille[i] = "O"
            score = minimax(grille, 0, False)
            grille[i] = ""
            if score > meilleur_score:
                meilleur_score = score
                coup = i
        return coup

    boutons = []

    def actualiser_scores():
        score_x_txt.value = str(scores["X"])
        score_nul_txt.value = str(scores["Nul"])
        score_o_txt.value = str(scores["O"])

    def finir_partie(gagnant, combo):
        nonlocal jeu_actif
        jeu_actif = False
        scores[gagnant] += 1
        actualiser_scores()
        if gagnant == "Nul":
            statut_texte.value = "Match nul !"
            statut_texte.color = "#FBBF24"
        else:
            statut_texte.value = f"{'L\'IA (O)' if mode_ia and gagnant == 'O' else 'Joueur ' + gagnant} a gagné !"
            statut_texte.color = "#38BDF8" if gagnant == "X" else "#F43F5E"
            for idx in combo:
                boutons[idx].bgcolor = "#1E3A8A" if gagnant == "X" else "#881337"

    def jouer_coup(index):
        nonlocal joueur_actuel
        if not jeu_actif or grille[index] != "":
            return

        grille[index] = joueur_actuel
        boutons[index].content.value = joueur_actuel
        boutons[index].content.color = "#38BDF8" if joueur_actuel == "X" else "#F43F5E"

        gagnant, combo = verifier_gagnant(grille)
        if gagnant:
            finir_partie(gagnant, combo)
            page.update()
            return

        joueur_actuel = "O" if joueur_actuel == "X" else "X"

        if mode_ia and joueur_actuel == "O":
            coup_ia = meilleur_coup_ia()
            if coup_ia != -1:
                grille[coup_ia] = "O"
                boutons[coup_ia].content.value = "O"
                boutons[coup_ia].content.color = "#F43F5E"
                gagnant, combo = verifier_gagnant(grille)
                if gagnant:
                    finir_partie(gagnant, combo)
                    page.update()
                    return
                joueur_actuel = "X"
                statut_texte.value = "À toi de jouer (X)"
                statut_texte.color = "#38BDF8"
        else:
            statut_texte.value = f"Tour du joueur {joueur_actuel}"
            statut_texte.color = "#38BDF8" if joueur_actuel == "X" else "#F43F5E"

        page.update()

    def reinitialiser(e=None):
        nonlocal grille, joueur_actuel, jeu_actif
        grille = [""] * 9
        joueur_actuel = "X"
        jeu_actif = True
        statut_texte.value = "À toi de jouer (X)" if mode_ia else "Tour du joueur X"
        statut_texte.color = "#38BDF8"
        for btn in boutons:
            btn.content.value = ""
            btn.bgcolor = "#1E293B"
        page.update()

    def changer_mode(e):
        nonlocal mode_ia
        mode_ia = (e.control.value == "ia")
        selecteur_difficulte.visible = mode_ia
        scores["X"] = scores["O"] = scores["Nul"] = 0
        actualiser_scores()
        reinitialiser()

    def changer_difficulte(e):
        nonlocal niveau_ia
        niveau_ia = e.control.value
        scores["X"] = scores["O"] = scores["Nul"] = 0
        actualiser_scores()
        reinitialiser()

    for i in range(9):
        btn = ft.Container(
            content=ft.Text("", size=42, weight=ft.FontWeight.BOLD),
            width=95,
            height=95,
            bgcolor="#1E293B",
            border_radius=16,
            alignment=ft.Alignment(0, 0),
            on_click=lambda e, idx=i: jouer_coup(idx),
            animate=ft.Animation(200, ft.AnimationCurve.EASE_OUT),
        )
        boutons.append(btn)

    grille_ui = ft.Column(
        [
            ft.Row(boutons[0:3], alignment=ft.MainAxisAlignment.CENTER, spacing=12),
            ft.Row(boutons[3:6], alignment=ft.MainAxisAlignment.CENTER, spacing=12),
            ft.Row(boutons[6:9], alignment=ft.MainAxisAlignment.CENTER, spacing=12),
        ],
        spacing=12,
    )

    tableau_scores = ft.Row(
        [
            ft.Container(
                content=ft.Column([ft.Text("JOUEUR X", size=12, color="#94A3B8"), score_x_txt], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor="#1E293B", padding=12, border_radius=12, expand=True
            ),
            ft.Container(
                content=ft.Column([ft.Text("NULS", size=12, color="#94A3B8"), score_nul_txt], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor="#1E293B", padding=12, border_radius=12, expand=True
            ),
            ft.Container(
                content=ft.Column([ft.Text("IA / O", size=12, color="#94A3B8"), score_o_txt], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                bgcolor="#1E293B", padding=12, border_radius=12, expand=True
            ),
        ],
        spacing=10,
    )

    selecteur_mode = ft.RadioGroup(
        value="ia",
        on_change=changer_mode,
        content=ft.Row(
            [
                ft.Radio(value="ia", label="Contre l'IA"),
                ft.Radio(value="2p", label="2 Joueurs"),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
    )

    selecteur_difficulte = ft.RadioGroup(
        value="moyen",
        on_change=changer_difficulte,
        content=ft.Row(
            [
                ft.Radio(value="facile", label="Facile"),
                ft.Radio(value="moyen", label="Moyen"),
                ft.Radio(value="imbattable", label="Pro"),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
    )

    bouton_rejouer = ft.Button(
        "Nouvelle partie",
        icon=ft.Icons.REFRESH,
        bgcolor="#2563EB",
        color="white",
        height=48,
        on_click=reinitialiser,
    )

    page.add(
        ft.Text("MORPION PRO", size=28, weight=ft.FontWeight.BOLD, color="white"),
        selecteur_mode,
        selecteur_difficulte,
        tableau_scores,
        ft.Container(height=6),
        statut_texte,
        ft.Container(height=6),
        grille_ui,
        ft.Container(height=12),
        bouton_rejouer,
    )

ft.run(main)
