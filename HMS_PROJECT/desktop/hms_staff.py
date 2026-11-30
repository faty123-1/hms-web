import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, date
import mysql.connector
from PIL import Image, ImageTk
import base64
from io import BytesIO
from tkinter import filedialog

# ─── PALETTE DE COULEURS ───────────────────────────────────────────────────────
C_SIDEBAR      = "#0a1931"
C_SIDEBAR_HOVER= "#1e3a5f"
C_PRIMARY      = "#2563eb"
C_PRIMARY_DARK = "#1d4ed8"
C_BG           = "#f0f4fa"
C_WHITE        = "#ffffff"
C_TEXT         = "#1e293b"
C_MUTED        = "#64748b"
C_BORDER       = "#e2e8f0"
C_SUCCESS      = "#10b981"
C_WARNING      = "#f59e0b"
C_DANGER       = "#ef4444"
C_CARD         = "#ffffff"
C_ACCENT       = "#3b82f6"
C_HEADER_BG    = "#f8fafc"

# ─── BASE DE DONNÉES ───────────────────────────────────────────────────────────
def get_db():
    try:
        return mysql.connector.connect(
            host="localhost", user="root", password="Fati@123", database="hms"
        )
    except Exception as e:
        messagebox.showerror("Erreur DB", str(e))
        return None

def db_query(sql, params=(), fetchone=False):
    db = get_db()
    if not db: return None
    try:
        cur = db.cursor()
        cur.execute(sql, params)
        result = cur.fetchone() if fetchone else cur.fetchall()
        db.close()
        return result
    except Exception as e:
        messagebox.showerror("Erreur", str(e))
        db.close()
        return None

def db_execute(sql, params=()):
    db = get_db()
    if not db: return False
    try:
        cur = db.cursor()
        cur.execute(sql, params)
        db.commit()
        db.close()
        return True
    except Exception as e:
        messagebox.showerror("Erreur", str(e))
        db.close()
        return False

# ─── WIDGETS RÉUTILISABLES ─────────────────────────────────────────────────────
class FlatButton(tk.Button):
    def __init__(self, master, text="", bg=C_PRIMARY, fg=C_WHITE, hover=None, **kw):
        self._bg = bg
        self._hover = hover or C_PRIMARY_DARK if bg == C_PRIMARY else bg
        super().__init__(master, text=text, bg=bg, fg=fg,
                         font=("Segoe UI", 9, "bold"), relief="flat",
                         cursor="hand2", bd=0, padx=14, pady=7, **kw)
        self.bind("<Enter>", lambda e: self.config(bg=self._hover))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))

class Card(tk.Frame):
    def __init__(self, master, **kw):
        super().__init__(master, bg=C_CARD, highlightthickness=1,
                         highlightbackground=C_BORDER, **kw)

class SectionLabel(tk.Label):
    def __init__(self, master, text, **kw):
        super().__init__(master, text=text, font=("Segoe UI", 18, "bold"),
                         bg=C_BG, fg=C_TEXT, **kw)

class SmallLabel(tk.Label):
    def __init__(self, master, text, color=C_MUTED, **kw):
        super().__init__(master, text=text, font=("Segoe UI", 9),
                         bg=C_CARD, fg=color, **kw)

def make_tree(parent, cols, col_widths=None):
    frame = tk.Frame(parent, bg=C_BG)
    frame.pack(expand=True, fill="both", pady=8)

    style = ttk.Style()
    style.configure("HMS.Treeview", background=C_WHITE, foreground=C_TEXT,
                    rowheight=34, fieldbackground=C_WHITE, font=("Segoe UI", 9),
                    borderwidth=0)
    style.configure("HMS.Treeview.Heading", background=C_HEADER_BG, foreground=C_MUTED,
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("HMS.Treeview", background=[("selected", C_PRIMARY)], foreground=[("selected", C_WHITE)])

    vsb = ttk.Scrollbar(frame, orient="vertical")
    hsb = ttk.Scrollbar(frame, orient="horizontal")
    tree = ttk.Treeview(frame, columns=cols, show="headings", style="HMS.Treeview",
                         yscrollcommand=vsb.set, xscrollcommand=hsb.set)
    vsb.config(command=tree.yview)
    hsb.config(command=tree.xview)

    for i, col in enumerate(cols):
        w = col_widths[i] if col_widths and i < len(col_widths) else 120
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="w")

    vsb.pack(side="right", fill="y")
    hsb.pack(side="bottom", fill="x")
    tree.pack(expand=True, fill="both")

    # Alternating row colors
    tree.tag_configure("odd",  background="#f8fafc")
    tree.tag_configure("even", background=C_WHITE)

    return tree

def fill_tree(tree, rows):
    tree.delete(*tree.get_children())
    for i, row in enumerate(rows):
        tag = "odd" if i % 2 else "even"
        tree.insert("", "end", values=row, tags=(tag,))

def stat_card(parent, title, value, subtitle, icon, color):
    card = Card(parent, padx=20, pady=16)
    card.pack(side="left", padx=8, expand=True, fill="both")

    top = tk.Frame(card, bg=C_CARD)
    top.pack(fill="x")
    tk.Label(top, text=icon, font=("Segoe UI", 22), bg=C_CARD, fg=color).pack(side="left")
    right = tk.Frame(top, bg=C_CARD)
    right.pack(side="right")

    tk.Label(card, text=title, font=("Segoe UI", 9), bg=C_CARD, fg=C_MUTED).pack(anchor="w", pady=(8,0))
    tk.Label(card, text=value, font=("Segoe UI", 26, "bold"), bg=C_CARD, fg=color).pack(anchor="w")
    tk.Label(card, text=subtitle, font=("Segoe UI", 8), bg=C_CARD, fg=C_MUTED).pack(anchor="w")

def action_bar(parent, *buttons):
    """Barre d'action avec boutons colorés"""
    bar = tk.Frame(parent, bg=C_BG)
    bar.pack(fill="x", pady=(0, 10))
    for (text, cmd, color) in buttons:
        hover = {C_PRIMARY: C_PRIMARY_DARK, C_DANGER: "#dc2626",
                 C_SUCCESS: "#059669", C_WARNING: "#d97706"}.get(color, color)
        FlatButton(bar, text=text, bg=color, fg=C_WHITE,
                   hover=hover, command=cmd).pack(side="left", padx=(0, 8))
    return bar

def search_bar(parent, on_search, placeholder="Rechercher..."):
    frame = tk.Frame(parent, bg=C_BG)
    frame.pack(fill="x", pady=(0, 8))

    tk.Label(frame, text="🔍", bg=C_BG, fg=C_MUTED, font=("Segoe UI", 11)).pack(side="left", padx=(0,4))
    var = tk.StringVar()
    entry = tk.Entry(frame, textvariable=var, font=("Segoe UI", 10), bd=1,
                     relief="solid", bg=C_WHITE, fg=C_TEXT, width=30)
    entry.pack(side="left")
    entry.insert(0, placeholder)
    entry.config(fg="gray")
    entry.bind("<FocusIn>",  lambda e: (entry.delete(0,"end"), entry.config(fg=C_TEXT)) if entry.get()==placeholder else None)
    entry.bind("<FocusOut>", lambda e: (entry.insert(0,placeholder), entry.config(fg="gray")) if not entry.get() else None)
    var.trace("w", lambda *a: on_search(var.get() if var.get()!=placeholder else ""))
    return var

# ─── DIALOG GENERIQUE ──────────────────────────────────────────────────────────
class FormDialog(tk.Toplevel):
    def __init__(self, parent, title, fields, on_submit, initial=None):
        super().__init__(parent)
        self.title(title)
        self.configure(bg=C_BG)
        self.resizable(False, False)
        self.grab_set()

        tk.Label(self, text=title, font=("Segoe UI", 14, "bold"),
                 bg=C_BG, fg=C_TEXT).pack(pady=(20,10), padx=30)

        self.vars = {}
        form = Card(self, padx=24, pady=20)
        form.pack(padx=30, pady=10, fill="x")

        for (label, key, ftype, opts) in fields:
            tk.Label(form, text=label, font=("Segoe UI", 9, "bold"),
                     bg=C_CARD, fg=C_TEXT, anchor="w").pack(fill="x", pady=(8,2))

            if ftype == "text":
                var = tk.StringVar(value=initial.get(key,"") if initial else "")
                entry = tk.Entry(form, textvariable=var, font=("Segoe UI", 10),
                                  bd=1, relief="solid", bg=C_WHITE)
                entry.pack(fill="x", pady=(0,4))
                self.vars[key] = var

            elif ftype == "password":
                var = tk.StringVar(value=initial.get(key,"") if initial else "")
                entry = tk.Entry(form, textvariable=var, font=("Segoe UI", 10),
                                  bd=1, relief="solid", bg=C_WHITE, show="*")
                entry.pack(fill="x", pady=(0,4))
                self.vars[key] = var

            elif ftype == "combo":
                var = tk.StringVar(value=initial.get(key, opts[0]) if initial else opts[0])
                cb = ttk.Combobox(form, textvariable=var, values=opts,
                                   font=("Segoe UI", 10), state="readonly")
                cb.pack(fill="x", pady=(0,4))
                self.vars[key] = var

            elif ftype == "text_area":
                var = tk.StringVar(value=initial.get(key,"") if initial else "")
                text_widget = tk.Text(form, font=("Segoe UI", 10), bd=1,
                                       relief="solid", bg=C_WHITE, height=4)
                if initial and initial.get(key):
                    text_widget.insert("1.0", initial[key])
                text_widget.pack(fill="x", pady=(0,4))
                self.vars[key] = text_widget  # store widget for Text

        btn_frame = tk.Frame(self, bg=C_BG)
        btn_frame.pack(pady=15, padx=30, fill="x")
        FlatButton(btn_frame, text="Annuler", bg="#6b7280", hover="#4b5563",
                   command=self.destroy).pack(side="right", padx=(8,0))
        FlatButton(btn_frame, text="Enregistrer", bg=C_SUCCESS, hover="#059669",
                   command=lambda: self._submit(on_submit)).pack(side="right")

    def _submit(self, on_submit):
        data = {}
        for key, widget in self.vars.items():
            if isinstance(widget, tk.Text):
                data[key] = widget.get("1.0", "end-1c")
            else:
                data[key] = widget.get()
        on_submit(data)
        self.destroy()

# ─── APPLICATION PRINCIPALE ────────────────────────────────────────────────────
class HMSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("HMS Professional")
        self.root.geometry("1280x820")
        self.root.minsize(1100, 700)
        self.root.configure(bg=C_BG)
        self.current_user = None
        self.current_role = None
        self.current_doctor_id = None
        self._setup_ttk()
        self.show_login()

    def _setup_ttk(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TCombobox", font=("Segoe UI", 10))
        s.configure("Horizontal.TSeparator", background=C_BORDER)

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    # ══════════════════════════════════════════════════════════════════════════
    # LOGIN
    # ══════════════════════════════════════════════════════════════════════════
    def show_login(self):
        self.clear()
        self.root.configure(bg=C_WHITE)

        # --- CONFIGURATION DES PROPORTIONS ---
        left_width_ratio = 0.7  # 70% pour l'image
        
        # Frame conteneur gauche
        left_panel = tk.Frame(self.root, bg=C_SIDEBAR)
        left_panel.place(relx=0, rely=0, relwidth=left_width_ratio, relheight=1)

        # --- GESTION DE L'IMAGE ET DE L'OVERLAY ---
        try:
            # 1. Ouvrir l'image originale
            img = Image.open("./bg.jpg").convert("RGBA")
            
            # 2. Redimensionner l'image pour remplir le panneau gauche
            # On récupère une taille estimée basée sur l'écran
            w = int(self.root.winfo_screenwidth() * left_width_ratio)
            h = self.root.winfo_screenheight()
            img = img.resize((w, h), Image.Resampling.LANCZOS)

            # 3. CRÉER L'OVERLAY (Calque semi-transparent)
            # On crée une image de la même taille, remplie de la couleur C_SIDEBAR (#0a1931)
            # Le 4ème paramètre (180) est l'opacité (0=invisible, 255=opaque)
            overlay = Image.new('RGBA', img.size, (10, 25, 49, 190)) 
            
            # 4. Fusionner l'image et l'overlay
            combined = Image.alpha_composite(img, overlay)
            
            # 5. Convertir pour Tkinter
            self.bg_image = ImageTk.PhotoImage(combined)
            
            # Affichage dans un Label
            bg_label = tk.Label(left_panel, image=self.bg_image, bd=0)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            
        except Exception as e:
            print(f"Erreur image: {e}")
            # Fallback si l'image n'existe pas
            bg_label = tk.Label(left_panel, bg=C_SIDEBAR)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # --- TEXTE AU DESSUS DE L'OVERLAY ---
        # Note: bg="#0a1931" correspond exactement à l'overlay pour être invisible
        tk.Label(bg_label, text="🏥", font=("Segoe UI", 85), 
                 bg="#0a1931", fg=C_WHITE).place(relx=.5, rely=.35, anchor="center")
        
        tk.Label(bg_label, text="HMS PRO", font=("Segoe UI", 48, "bold"), 
                 bg="#0a1931", fg=C_WHITE).place(relx=.5, rely=.50, anchor="center")
        
        tk.Label(bg_label, text="Système de Gestion Hospitalière Avancé", font=("Segoe UI", 16),
                 bg="#0a1931", fg="#94a3b8").place(relx=.5, rely=.58, anchor="center")

        # --- PANEL DROIT (30% pour le formulaire) ---
        right_panel = tk.Frame(self.root, bg=C_WHITE)
        right_panel.place(relx=left_width_ratio, rely=0, relwidth=1-left_width_ratio, relheight=1)

        form_container = tk.Frame(right_panel, bg=C_WHITE)
        form_container.place(relx=.5, rely=.5, anchor="center")

        tk.Label(form_container, text="Connexion", font=("Segoe UI", 24, "bold"),
                 bg=C_WHITE, fg=C_TEXT).pack(pady=(0,5))
        tk.Label(form_container, text="Veuillez saisir vos identifiants",
                 font=("Segoe UI", 10), bg=C_WHITE, fg=C_MUTED).pack(pady=(0,35))

        # Champs du formulaire
        def create_entry(label, show=""):
            tk.Label(form_container, text=label, font=("Segoe UI", 9, "bold"),
                     bg=C_WHITE, fg=C_TEXT).pack(anchor="w")
            e = tk.Entry(form_container, font=("Segoe UI", 11), width=32,
                         bd=1, relief="solid", bg="#f8fafc", show=show)
            e.pack(pady=(5,15), ipady=8)
            return e

        self.ent_user = create_entry("Nom d'utilisateur")
        self.ent_pass = create_entry("Mot de passe", "*")

        FlatButton(form_container, text="SE CONNECTER", bg=C_PRIMARY,
                   command=self._login).pack(fill="x", ipady=6, pady=(10,0))
    
    def _login(self):
        u, p = self.ent_user.get().strip(), self.ent_pass.get().strip()
        row = db_query(
            "SELECT username, role FROM users WHERE username=%s AND password=%s AND role!='patient'",
            (u, p), fetchone=True
        )
        if row:
            self.current_user, self.current_role = row
            # Get doctor ID if applicable
            if self.current_role == "doctor":
                dr = db_query("SELECT id FROM doctors WHERE user_id=(SELECT id FROM users WHERE username=%s)",
                              (self.current_user,), fetchone=True)
                self.current_doctor_id = dr[0] if dr else None
            self.root.configure(bg=C_BG)
            self.show_main()
        else:
            messagebox.showerror("Accès refusé", "Identifiants invalides ou accès non autorisé.")

    # ══════════════════════════════════════════════════════════════════════════
    # LAYOUT PRINCIPAL
    # ══════════════════════════════════════════════════════════════════════════
    def show_main(self):
        self.clear()

        # ── Sidebar ──────────────────────────────────────────────────────────
        sidebar = tk.Frame(self.root, bg=C_SIDEBAR, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo
        logo = tk.Frame(sidebar, bg=C_SIDEBAR, pady=20)
        logo.pack(fill="x")
        tk.Label(logo, text="🏥  HMS PRO", font=("Segoe UI", 15, "bold"),
                 bg=C_SIDEBAR, fg="#3fa9f5").pack()

        # User badge
        badge = tk.Frame(sidebar, bg="#10294a", padx=12, pady=10)
        badge.pack(fill="x", padx=10, pady=(0,12))
        tk.Label(badge, text=f"👤  {self.current_user}", font=("Segoe UI", 10, "bold"),
                 bg="#10294a", fg=C_WHITE, anchor="w").pack(fill="x")
        role_colors = {"admin": "#f59e0b", "secretaire": "#10b981", "doctor": "#3b82f6"}
        role_labels = {"admin": "Administrateur", "secretaire": "Secrétaire", "doctor": "Médecin"}
        tk.Label(badge, text=role_labels.get(self.current_role,""),
                 font=("Segoe UI", 8), bg="#10294a",
                 fg=role_colors.get(self.current_role,"white"), anchor="w").pack(fill="x")

        # Separator
        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", padx=10, pady=4)

        # Menu items per role
        self.content = tk.Frame(self.root, bg=C_BG, padx=28, pady=24)
        self.content.pack(side="right", expand=True, fill="both")

        
        menus = {
            "admin": [
                ("📊  Tableau de bord",   self.view_dashboard),
                ("👥  Utilisateurs",      self.view_users),
                ("👨‍⚕️  Médecins",          self.view_doctors),
                ("🧑‍🤝‍🧑  Patients",          self.view_patients),
                ("📅  Rendez-vous",       self.view_appointments),
                ("💰  Facturation",       self.view_billing),
                ("⚙️  Paramètres",        self.view_settings),
            ],
            "secretaire": [
                ("📊  Tableau de bord",   self.view_dashboard),
                ("🧑‍🤝‍🧑  Patients",          self.view_patients),
                ("📅  Rendez-vous",       self.view_appointments),
                ("💰  Facturation",       self.view_billing),
                ("⚙️  Paramètres",        self.view_settings), 
            ],
            "doctor": [
                ("📅  Mes Rendez-vous",   self.view_appointments),
                ("🧑‍🤝‍🧑  Mes Patients",       self.view_patients),
                ("📋  Dossiers médicaux", self.view_medical_records),
                ("⚙️  Paramètres",        self.view_settings),
            ],
        }

        self._active_btn = None

        def make_menu_btn(text, cmd):
            btn = tk.Button(sidebar, text=text, font=("Segoe UI", 10), anchor="w",
                            bg=C_SIDEBAR, fg="#cbd5e1", relief="flat",
                            padx=18, pady=11, cursor="hand2",
                            activebackground=C_PRIMARY, activeforeground=C_WHITE,
                            command=lambda c=cmd, b=None: self._nav(c, btn))
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=C_SIDEBAR_HOVER) if b!=self._active_btn else None)
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=C_SIDEBAR if b!=self._active_btn else C_PRIMARY))
            return btn

        for (text, cmd) in menus.get(self.current_role, []):
            make_menu_btn(text, cmd)

        # Logout
        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", padx=10, pady=6)
        FlatButton(sidebar, text="🚪  Déconnexion", bg=C_DANGER, hover="#dc2626",
                   command=self._logout, anchor="w").pack(fill="x", padx=12, pady=8)

        # Default view
        if self.current_role == "doctor":
            self.view_appointments()
        else:
            self.view_dashboard()

    def _nav(self, cmd, btn):
        if self._active_btn:
            self._active_btn.config(bg=C_SIDEBAR, fg="#cbd5e1")
        self._active_btn = btn
        btn.config(bg=C_PRIMARY, fg=C_WHITE)
        cmd()

    def _logout(self):
        self.current_user = self.current_role = self.current_doctor_id = None
        self.show_login()

    def refresh_content(self, title, subtitle=""):
        for w in self.content.winfo_children():
            w.destroy()
        header = tk.Frame(self.content, bg=C_BG)
        header.pack(fill="x", pady=(0, 16))
        tk.Label(header, text=title, font=("Segoe UI", 20, "bold"),
                 bg=C_BG, fg=C_TEXT).pack(side="left")
        if subtitle:
            tk.Label(header, text=subtitle, font=("Segoe UI", 10),
                     bg=C_BG, fg=C_MUTED).pack(side="left", padx=(12,0), pady=(6,0))
        ttk.Separator(self.content, orient="horizontal").pack(fill="x", pady=(0,12))

   
    def _update_profile_photo(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.jpeg")])
        if not file_path:
            return

        try:
            img = Image.open(file_path)
            img.thumbnail((150, 150))
            
            buffered = BytesIO()
            img.save(buffered, format="JPEG")
            img_str = base64.b64encode(buffered.getvalue()).decode('utf-8')

            # On met à jour la table USERS pour que ça marche pour Admin, Secrétaire et Docteur
            sql = "UPDATE users SET photo = %s WHERE username = %s"
            if db_execute(sql, (img_str, self.current_user)):
                messagebox.showinfo("Succès", "Photo de profil mise à jour !")
                self.view_settings() 
        except Exception as e:
            messagebox.showerror("Erreur", str(e))


    # ══════════════════════════════════════════════════════════════════════════
    # TABLEAU DE BORD
    # ══════════════════════════════════════════════════════════════════════════
    def view_dashboard(self):
        self.refresh_content("Tableau de bord", "Vue d'ensemble")

        # Stats row
        stats_row = tk.Frame(self.content, bg=C_BG)
        stats_row.pack(fill="x", pady=(0,20))

        nb_patients = db_query("SELECT COUNT(*) FROM patients", fetchone=True)
        nb_doctors  = db_query("SELECT COUNT(*) FROM doctors",  fetchone=True)
        nb_rdv      = db_query("SELECT COUNT(*) FROM appointments WHERE MONTH(appointment_date)=MONTH(NOW())", fetchone=True)
        nb_bills    = db_query("SELECT COALESCE(SUM(amount),0) FROM bills WHERE payment_status='Payé'", fetchone=True)

        stat_card(stats_row, "Total Patients",    str(nb_patients[0] if nb_patients else 0), "Tous les patients",         "🧑‍🤝‍🧑", C_PRIMARY)
        stat_card(stats_row, "Médecins",          str(nb_doctors[0]  if nb_doctors  else 0), "Total médecins",            "👨‍⚕️", C_SUCCESS)
        stat_card(stats_row, "Rendez-vous",       str(nb_rdv[0]      if nb_rdv      else 0), "Ce mois-ci",               "📅", C_WARNING)
        stat_card(stats_row, "Revenus",           f"{nb_bills[0] if nb_bills else 0:.0f} MAD","Factures payées",          "💰", "#8b5cf6")

        # Recent appointments
        tk.Label(self.content, text="Rendez-vous récents", font=("Segoe UI", 13, "bold"),
                 bg=C_BG, fg=C_TEXT, anchor="w").pack(fill="x", pady=(0,6))

        cols = ("ID","Patient","Médecin","Date","Heure","Statut")
        widths = (50, 160, 160, 100, 80, 100)
        tree = make_tree(self.content, cols, widths)

        rows = db_query("""
            SELECT a.id, p.nom, d.nom, a.appointment_date, a.appointment_time, a.status
            FROM appointments a
            JOIN patients p ON a.patient_id=p.id
            JOIN doctors  d ON a.doctor_id=d.id
            ORDER BY a.appointment_date DESC LIMIT 10
        """) or []
        fill_tree(tree, rows)

    # ══════════════════════════════════════════════════════════════════════════
    # UTILISATEURS (Admin seulement)
    # ══════════════════════════════════════════════════════════════════════════
    def view_users(self):
        self.refresh_content("Gestion des Utilisateurs")

        action_bar(self.content,
                   ("+ Ajouter un utilisateur", self._add_user, C_PRIMARY),
                   ("🗑  Supprimer",             self._delete_user, C_DANGER))

        cols = ("ID","Nom d'utilisateur","Rôle")
        widths = (60, 220, 160)
        self.tree_users = make_tree(self.content, cols, widths)
        self._load_users()

    def _load_users(self):
        rows = db_query("SELECT id, username, role FROM users WHERE role!='patient' ORDER BY id") or []
        fill_tree(self.tree_users, rows)

    def _add_user(self):
        fields = [
            ("Nom d'utilisateur", "username", "text", None),
            ("Mot de passe",      "password", "password", None),
            ("Rôle",              "role",     "combo", ["admin","secretaire","doctor"]),
        ]
        def save(d):
            if db_execute("INSERT INTO users(username,password,role) VALUES(%s,%s,%s)",
                           (d["username"], d["password"], d["role"])):
                messagebox.showinfo("Succès", "Utilisateur créé.")
                self._load_users()
        FormDialog(self.root, "Ajouter un Utilisateur", fields, save)

    def _delete_user(self):
        sel = self.tree_users.selection()
        if not sel:
            messagebox.showwarning("Sélection", "Veuillez sélectionner un utilisateur.")
            return
        uid = self.tree_users.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmer", "Supprimer cet utilisateur ?"):
            if db_execute("DELETE FROM users WHERE id=%s", (uid,)):
                self._load_users()

    # ══════════════════════════════════════════════════════════════════════════
    # MÉDECINS
    # ══════════════════════════════════════════════════════════════════════════
    def view_doctors(self):
        self.refresh_content("Gestion des Médecins")

        action_bar(self.content,
                   ("+ Ajouter un Médecin", self._add_doctor, C_PRIMARY),
                   ("✏  Modifier",          self._edit_doctor, C_WARNING),
                   ("🗑  Supprimer",         self._delete_doctor, C_DANGER))

        search_bar(self.content, self._search_doctors, "Rechercher un médecin...")

        cols = ("ID","Nom","Spécialité","Téléphone","Utilisateur lié")
        widths = (50, 180, 160, 130, 150)
        self.tree_doc = make_tree(self.content, cols, widths)
        self._load_doctors()

    def _load_doctors(self, q=""):
        sql = """SELECT d.id, d.nom, d.specialite, d.telephone, COALESCE(u.username,'—')
                 FROM doctors d LEFT JOIN users u ON d.user_id=u.id
                 WHERE d.nom LIKE %s OR d.specialite LIKE %s ORDER BY d.id"""
        rows = db_query(sql, (f"%{q}%", f"%{q}%")) or []
        fill_tree(self.tree_doc, rows)

    def _search_doctors(self, q): self._load_doctors(q)

    def _add_doctor(self):
        users = db_query("SELECT id, username FROM users WHERE role='doctor'") or []
        user_opts = ["— Aucun —"] + [f"{r[0]}:{r[1]}" for r in users]
        fields = [
            ("Nom complet",  "nom",       "text",  None),
            ("Spécialité",   "specialite","text",  None),
            ("Téléphone",    "telephone", "text",  None),
            ("Compte utilisateur", "user","combo", user_opts),
        ]
        def save(d):
            uid = None
            if d["user"] and d["user"] != "— Aucun —":
                uid = int(d["user"].split(":")[0])
            if db_execute("INSERT INTO doctors(nom,specialite,telephone,user_id) VALUES(%s,%s,%s,%s)",
                           (d["nom"],d["specialite"],d["telephone"],uid)):
                messagebox.showinfo("Succès","Médecin ajouté.")
                self._load_doctors()
        FormDialog(self.root,"Ajouter un Médecin", fields, save)

    def _edit_doctor(self):
        sel = self.tree_doc.selection()
        if not sel:
            messagebox.showwarning("Sélection","Sélectionnez un médecin."); return
        v = self.tree_doc.item(sel[0])["values"]
        did, nom, spec, tel = v[0], v[1], v[2], v[3]
        fields = [
            ("Nom complet",  "nom",        "text", None),
            ("Spécialité",   "specialite", "text", None),
            ("Téléphone",    "telephone",  "text", None),
        ]
        def save(d):
            if db_execute("UPDATE doctors SET nom=%s,specialite=%s,telephone=%s WHERE id=%s",
                           (d["nom"],d["specialite"],d["telephone"],did)):
                messagebox.showinfo("Succès","Médecin modifié.")
                self._load_doctors()
        FormDialog(self.root,"Modifier le Médecin", fields, save,
                   initial={"nom":nom,"specialite":spec,"telephone":tel})

    def _delete_doctor(self):
        sel = self.tree_doc.selection()
        if not sel: messagebox.showwarning("Sélection","Sélectionnez un médecin."); return
        did = self.tree_doc.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmer","Supprimer ce médecin ?"):
            if db_execute("DELETE FROM doctors WHERE id=%s",(did,)): self._load_doctors()

    # ══════════════════════════════════════════════════════════════════════════
    # PATIENTS
    # ══════════════════════════════════════════════════════════════════════════
    def view_patients(self):
        self.refresh_content("Gestion des Patients")

        btns = [("+ Nouveau Patient", self._add_patient, C_PRIMARY),
                ("✏  Modifier",        self._edit_patient, C_WARNING),
                ("📋  Dossier médical", self._view_patient_record, C_SUCCESS)]
        if self.current_role in ("admin",):
            btns.append(("🗑  Supprimer", self._delete_patient, C_DANGER))
        action_bar(self.content, *btns)

        search_bar(self.content, self._search_patients, "Rechercher un patient...")

        cols = ("ID","Nom complet","Âge","Téléphone")
        widths = (50, 200, 70, 140)
        self.tree_pat = make_tree(self.content, cols, widths)
        self._load_patients()

    def _load_patients(self, q=""):
        if self.current_role == "doctor" and self.current_doctor_id:
            sql = """SELECT DISTINCT p.id,p.nom,p.age,p.telephone
                     FROM patients p JOIN appointments a ON p.id=a.patient_id
                     WHERE a.doctor_id=%s AND (p.nom LIKE %s OR p.telephone LIKE %s)"""
            rows = db_query(sql, (self.current_doctor_id, f"%{q}%", f"%{q}%")) or []
        else:
            sql = "SELECT id,nom,age,telephone FROM patients WHERE nom LIKE %s OR telephone LIKE %s ORDER BY id"
            rows = db_query(sql, (f"%{q}%", f"%{q}%")) or []
        fill_tree(self.tree_pat, rows)

    def _search_patients(self, q): self._load_patients(q)

    def _add_patient(self):
        fields = [
            ("Nom complet","nom",  "text",None),
            ("Âge",        "age",  "text",None),
            ("Téléphone",  "tel",  "text",None),
        ]
        def save(d):
            if db_execute("INSERT INTO patients(nom,age,telephone) VALUES(%s,%s,%s)",
                           (d["nom"],d["age"],d["tel"])):
                messagebox.showinfo("Succès","Patient ajouté.")
                self._load_patients()
        FormDialog(self.root,"Nouveau Patient",fields,save)

    def _edit_patient(self):
        sel = self.tree_pat.selection()
        if not sel: messagebox.showwarning("Sélection","Sélectionnez un patient."); return
        v = self.tree_pat.item(sel[0])["values"]
        pid, nom, age, tel = v[0], v[1], v[2], v[3]
        fields = [
            ("Nom complet","nom","text",None),
            ("Âge",        "age","text",None),
            ("Téléphone",  "tel","text",None),
        ]
        def save(d):
            if db_execute("UPDATE patients SET nom=%s,age=%s,telephone=%s WHERE id=%s",
                           (d["nom"],d["age"],d["tel"],pid)):
                messagebox.showinfo("Succès","Patient modifié.")
                self._load_patients()
        FormDialog(self.root,"Modifier Patient",fields,save,
                   initial={"nom":nom,"age":str(age),"tel":str(tel)})

    def _delete_patient(self):
        sel = self.tree_pat.selection()
        if not sel: messagebox.showwarning("Sélection","Sélectionnez un patient."); return
        pid = self.tree_pat.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmer","Supprimer ce patient ?"):
            if db_execute("DELETE FROM patients WHERE id=%s",(pid,)): self._load_patients()

    def _view_patient_record(self):
        sel = self.tree_pat.selection()
        if not sel: messagebox.showwarning("Sélection","Sélectionnez un patient."); return
        pid = self.tree_pat.item(sel[0])["values"][0]
        pnom= self.tree_pat.item(sel[0])["values"][1]
        self._show_patient_detail(pid, pnom)

    def _show_patient_detail(self, pid, pnom):
        win = tk.Toplevel(self.root)
        win.title(f"Dossier — {pnom}")
        win.geometry("720x560")
        win.configure(bg=C_BG)
        win.grab_set()

        tk.Label(win, text=f"📋  Dossier de {pnom}", font=("Segoe UI",14,"bold"),
                 bg=C_BG, fg=C_TEXT).pack(pady=(16,4), padx=20, anchor="w")
        ttk.Separator(win, orient="horizontal").pack(fill="x", padx=20, pady=(0,12))

        # Tabs
        tabs = ttk.Notebook(win)
        tabs.pack(expand=True, fill="both", padx=20, pady=4)

        # Tab 1: Infos
        tab_info = tk.Frame(tabs, bg=C_WHITE)
        tabs.add(tab_info, text="Informations")
        info = db_query("SELECT nom,age,telephone FROM patients WHERE id=%s",(pid,),fetchone=True)
        if info:
            for label, val in [("Nom complet",info[0]),("Âge",str(info[1])),("Téléphone",str(info[2]))]:
                r = tk.Frame(tab_info, bg=C_WHITE)
                r.pack(fill="x", padx=20, pady=6)
                tk.Label(r, text=label+":", font=("Segoe UI",9,"bold"), bg=C_WHITE, fg=C_MUTED, width=16, anchor="w").pack(side="left")
                tk.Label(r, text=val, font=("Segoe UI",10), bg=C_WHITE, fg=C_TEXT).pack(side="left")

        # Tab 2: Rendez-vous
        tab_rdv = tk.Frame(tabs, bg=C_WHITE)
        tabs.add(tab_rdv, text="Rendez-vous")
        cols = ("Date","Heure","Médecin","Statut")
        tree_rdv = make_tree(tab_rdv, cols, (110,80,170,100))
        rows = db_query("""SELECT a.appointment_date, a.appointment_time, d.nom, a.status
                           FROM appointments a JOIN doctors d ON a.doctor_id=d.id
                           WHERE a.patient_id=%s ORDER BY a.appointment_date DESC""", (pid,)) or []
        fill_tree(tree_rdv, rows)

        # Tab 3: Dossier médical
        tab_med = tk.Frame(tabs, bg=C_WHITE)
        tabs.add(tab_med, text="Historique médical")
        cols2 = ("Date","Médecin","Diagnostic","Ordonnance")
        tree_med = make_tree(tab_med, cols2, (120,160,180,200))
        rows2 = db_query("""SELECT mr.date_record, d.nom, mr.diagnostic, mr.prescription
                            FROM medical_records mr JOIN doctors d ON mr.doctor_id=d.id
                            WHERE mr.patient_id=%s ORDER BY mr.date_record DESC""", (pid,)) or []
        fill_tree(tree_med, rows2)

        # Tab 4: Factures
        tab_bill = tk.Frame(tabs, bg=C_WHITE)
        tabs.add(tab_bill, text="Factures")
        cols3 = ("ID","Montant","Statut","Date")
        tree_bill = make_tree(tab_bill, cols3, (60,120,120,160))
        rows3 = db_query("SELECT id,amount,payment_status,created_at FROM bills WHERE patient_name=%s ORDER BY created_at DESC",
                          (pnom,)) or []
        fill_tree(tree_bill, rows3)

    # ══════════════════════════════════════════════════════════════════════════
    # RENDEZ-VOUS
    # ══════════════════════════════════════════════════════════════════════════
    def view_appointments(self):
        self.refresh_content("Rendez-vous")

        btns = []
        if self.current_role in ("admin","secretaire"):
            btns += [("+ Nouveau Rendez-vous", self._add_appointment, C_PRIMARY),
                     ("✏  Modifier statut",     self._change_status,   C_WARNING),
                     ("🗑  Supprimer",            self._delete_appointment, C_DANGER)]
        action_bar(self.content, *btns) if btns else None

        search_bar(self.content, self._search_rdv, "Rechercher patient ou médecin...")

        cols = ("ID","Patient","Médecin","Date","Heure","Statut")
        widths = (50,170,170,110,80,110)
        self.tree_rdv = make_tree(self.content, cols, widths)
        self._load_rdv()

    def _load_rdv(self, q=""):
        if self.current_role == "doctor" and self.current_doctor_id:
            sql = """SELECT a.id, p.nom, d.nom, a.appointment_date, a.appointment_time, a.status
                     FROM appointments a JOIN patients p ON a.patient_id=p.id
                     JOIN doctors d ON a.doctor_id=d.id
                     WHERE a.doctor_id=%s AND (p.nom LIKE %s OR d.nom LIKE %s)
                     ORDER BY a.appointment_date DESC"""
            rows = db_query(sql,(self.current_doctor_id,f"%{q}%",f"%{q}%")) or []
        else:
            sql = """SELECT a.id, p.nom, d.nom, a.appointment_date, a.appointment_time, a.status
                     FROM appointments a JOIN patients p ON a.patient_id=p.id
                     JOIN doctors d ON a.doctor_id=d.id
                     WHERE p.nom LIKE %s OR d.nom LIKE %s
                     ORDER BY a.appointment_date DESC"""
            rows = db_query(sql,(f"%{q}%",f"%{q}%")) or []
        fill_tree(self.tree_rdv, rows)

    def _search_rdv(self, q): self._load_rdv(q)

    def _add_appointment(self):
        patients = db_query("SELECT id,nom FROM patients ORDER BY nom") or []
        doctors  = db_query("SELECT id,nom FROM doctors  ORDER BY nom") or []
        pat_opts = [f"{r[0]}:{r[1]}" for r in patients]
        doc_opts = [f"{r[0]}:{r[1]}" for r in doctors]
        statuses = ["Confirmé","En attente","Annulé"]
        fields = [
            ("Patient",       "patient", "combo", pat_opts),
            ("Médecin",       "doctor",  "combo", doc_opts),
            ("Date (YYYY-MM-DD)","date", "text",  None),
            ("Heure (HH:MM)", "time",   "text",  None),
            ("Statut",        "status", "combo", statuses),
        ]
        def save(d):
            pid = int(d["patient"].split(":")[0])
            did = int(d["doctor"].split(":")[0])
            if db_execute("INSERT INTO appointments(patient_id,doctor_id,appointment_date,appointment_time,status) VALUES(%s,%s,%s,%s,%s)",
                           (pid,did,d["date"],d["time"],d["status"])):
                messagebox.showinfo("Succès","Rendez-vous créé.")
                self._load_rdv()
        FormDialog(self.root,"Nouveau Rendez-vous",fields,save)

    def _change_statusX(self):
        sel = self.tree_rdv.selection()
        if not sel: messagebox.showwarning("Sélection","Sélectionnez un rendez-vous."); return
        aid = self.tree_rdv.item(sel[0])["values"][0]
        statuses = ["Confirmé","En attente","Annulé"]
        fields = [("Nouveau statut","status","combo",statuses)]
        def save(d):
            if db_execute("UPDATE appointments SET status=%s WHERE id=%s",(d["status"],aid)):
                messagebox.showinfo("Succès","Statut mis à jour.")
                self._load_rdv()
        FormDialog(self.root,"Modifier le Statut",fields,save)


    def _change_status(self):
        # 1. Vérifier si une ligne est sélectionnée
        selected_item = self.tree_rdv.selection()
        if not selected_item:
            messagebox.showwarning("Sélection requise", "Veuillez sélectionner un rendez-vous dans la liste pour le modifier.")
            return

        # 2. Récupérer les valeurs de la ligne sélectionnée
        # Ordre des colonnes : ID (0), Patient (1), Médecin (2), Date (3), Heure (4), Statut (5)
        item_data = self.tree_rdv.item(selected_item[0])
        v = item_data['values']
        
        rdv_id = v[0]
        date_actuelle = v[3]
        heure_actuelle = v[4]
        statut_actuel = v[5]

        # 3. Définir les champs du formulaire
        # On permet de changer le statut ET de modifier la date/heure si besoin
        fields = [
            ("Statut du rendez-vous", "status", "combo", ["Confirmé", "En attente", "Annulé"]),
            ("Date (AAAA-MM-JJ)",     "date",   "text",  None),
            ("Heure (HH:MM)",          "time",   "text",  None),
        ]

        # 4. Fonction qui sera appelée lors du clic sur "Enregistrer" dans le dialogue
        def save_changes(data):
            sql = """
                UPDATE appointments 
                SET status = %s, appointment_date = %s, appointment_time = %s 
                WHERE id = %s
            """
            params = (data['status'], data['date'], data['time'], rdv_id)
            
            if db_execute(sql, params):
                messagebox.showinfo("Succès", f"Le rendez-vous #{rdv_id} a été mis à jour.")
                self._load_rdv() # Rafraîchir la liste immédiatement

        # 5. Ouvrir la fenêtre de dialogue
        FormDialog(
            self.root, 
            title="Confirmer / Modifier le rendez-vous", 
            fields=fields, 
            on_submit=save_changes,
            initial={
                "status": statut_actuel,
                "date": date_actuelle,
                "time": heure_actuelle
            }
        )

    def _delete_appointment(self):
        sel = self.tree_rdv.selection()
        if not sel: messagebox.showwarning("Sélection","Sélectionnez un rendez-vous."); return
        aid = self.tree_rdv.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmer","Supprimer ce rendez-vous ?"):
            if db_execute("DELETE FROM appointments WHERE id=%s",(aid,)): self._load_rdv()

    # ══════════════════════════════════════════════════════════════════════════
    # FACTURATION
    # ══════════════════════════════════════════════════════════════════════════
    def view_billing(self):
        self.refresh_content("Facturation")

        action_bar(self.content,
                   ("+ Nouvelle Facture", self._add_bill,    C_PRIMARY),
                   ("✏  Marquer Payé",    self._mark_paid,   C_SUCCESS),
                   ("🗑  Supprimer",       self._delete_bill, C_DANGER))

        search_bar(self.content, self._search_bills, "Rechercher un patient...")

        # Summary cards
        sumrow = tk.Frame(self.content, bg=C_BG)
        sumrow.pack(fill="x", pady=(0,10))
        total_paid    = db_query("SELECT COALESCE(SUM(amount),0) FROM bills WHERE payment_status='Payé'",    fetchone=True)
        total_pending = db_query("SELECT COALESCE(SUM(amount),0) FROM bills WHERE payment_status='En attente'",fetchone=True)
        for title, val, color in [("Total Payé",     f"{total_paid[0]:.2f} MAD",    C_SUCCESS),
                                   ("En Attente",     f"{total_pending[0]:.2f} MAD", C_WARNING)]:
            c = Card(sumrow, padx=16, pady=12)
            c.pack(side="left", padx=(0,12))
            tk.Label(c,text=title,font=("Segoe UI",9),bg=C_CARD,fg=C_MUTED).pack(anchor="w")
            tk.Label(c,text=val,  font=("Segoe UI",16,"bold"),bg=C_CARD,fg=color).pack(anchor="w")

        cols = ("ID","Patient","Montant (MAD)","Statut","Date")
        widths = (50,190,130,130,160)
        self.tree_bills = make_tree(self.content, cols, widths)
        self._load_bills()

    def _load_bills(self, q=""):
        rows = db_query("SELECT id,patient_name,amount,payment_status,created_at FROM bills WHERE patient_name LIKE %s ORDER BY created_at DESC",
                         (f"%{q}%",)) or []
        fill_tree(self.tree_bills, rows)

    def _search_bills(self, q): self._load_bills(q)

    def _add_bill(self):
        patients = db_query("SELECT nom FROM patients ORDER BY nom") or []
        pat_opts = [r[0] for r in patients]
        fields = [
            ("Patient",  "patient","combo",pat_opts),
            ("Montant (MAD)","amount","text",None),
            ("Statut",   "status","combo",["En attente","Payé"]),
        ]
        def save(d):
            if db_execute("INSERT INTO bills(patient_name,amount,payment_status) VALUES(%s,%s,%s)",
                           (d["patient"],d["amount"],d["status"])):
                messagebox.showinfo("Succès","Facture créée.")
                self._load_bills()
        FormDialog(self.root,"Nouvelle Facture",fields,save)

    def _mark_paid(self):
        sel = self.tree_bills.selection()
        if not sel: messagebox.showwarning("Sélection","Sélectionnez une facture."); return
        bid = self.tree_bills.item(sel[0])["values"][0]
        if db_execute("UPDATE bills SET payment_status='Payé' WHERE id=%s",(bid,)):
            messagebox.showinfo("Succès","Facture marquée comme payée.")
            self._load_bills()

    def _delete_bill(self):
        sel = self.tree_bills.selection()
        if not sel: messagebox.showwarning("Sélection","Sélectionnez une facture."); return
        bid = self.tree_bills.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirmer","Supprimer cette facture ?"):
            if db_execute("DELETE FROM bills WHERE id=%s",(bid,)): self._load_bills()

    # ══════════════════════════════════════════════════════════════════════════
    # DOSSIERS MÉDICAUX (Médecin)
    # ══════════════════════════════════════════════════════════════════════════
    def view_medical_records(self):
        self.refresh_content("Dossiers Médicaux")

        action_bar(self.content,
                   ("+ Ajouter compte-rendu", self._add_record, C_PRIMARY))

        cols = ("ID","Patient","Diagnostic","Ordonnance","Date")
        widths = (50,170,220,220,140)
        self.tree_mr = make_tree(self.content, cols, widths)
        self._load_records()

    def _load_records(self):
        if self.current_doctor_id:
            rows = db_query("""SELECT mr.id, p.nom, mr.diagnostic, mr.prescription, mr.date_record
                               FROM medical_records mr JOIN patients p ON mr.patient_id=p.id
                               WHERE mr.doctor_id=%s ORDER BY mr.date_record DESC""",
                             (self.current_doctor_id,)) or []
        else:
            rows = db_query("""SELECT mr.id, p.nom, mr.diagnostic, mr.prescription, mr.date_record
                               FROM medical_records mr JOIN patients p ON mr.patient_id=p.id
                               ORDER BY mr.date_record DESC""") or []
        fill_tree(self.tree_mr, rows)

    def _add_record(self):
        # Only patients that had appointment with this doctor
        if self.current_doctor_id:
            patients = db_query("""SELECT DISTINCT p.id, p.nom FROM patients p
                                   JOIN appointments a ON p.id=a.patient_id
                                   WHERE a.doctor_id=%s ORDER BY p.nom""",
                                 (self.current_doctor_id,)) or []
        else:
            patients = db_query("SELECT id,nom FROM patients ORDER BY nom") or []

        pat_opts = [f"{r[0]}:{r[1]}" for r in patients]
        if not pat_opts:
            messagebox.showinfo("Info","Aucun patient associé."); return

        fields = [
            ("Patient",     "patient",     "combo",     pat_opts),
            ("Diagnostic",  "diagnostic",  "text_area", None),
            ("Ordonnance",  "prescription","text_area", None),
        ]
        def save(d):
            pid = int(d["patient"].split(":")[0])
            did = self.current_doctor_id or 1
            if db_execute("INSERT INTO medical_records(patient_id,doctor_id,diagnostic,prescription) VALUES(%s,%s,%s,%s)",
                           (pid, did, d["diagnostic"], d["prescription"])):
                messagebox.showinfo("Succès","Compte-rendu ajouté.")
                self._load_records()
        FormDialog(self.root,"Ajouter un Compte-rendu",fields,save)

    # ══════════════════════════════════════════════════════════════════════════
    # PARAMÈTRES (Admin)
    # ══════════════════════════════════════════════════════════════════════════
    def view_settings(self):
        self.refresh_content("Paramètres", "Mon compte")

        outer = tk.Frame(self.content, bg=C_BG)
        outer.pack(fill="both", expand=True)

        profile_card = Card(outer, padx=28, pady=24)
        profile_card.pack(side="left", anchor="n", padx=(0,20))

        # Récupérer la photo depuis la table USERS
        res = db_query("SELECT photo FROM users WHERE username=%s", (self.current_user,), fetchone=True)
        photo_data = res[0] if res else None

        if photo_data:
            try:
                img_bytes = base64.b64decode(photo_data)
                img_pil = Image.open(BytesIO(img_bytes))
                self.profile_img_tk = ImageTk.PhotoImage(img_pil)
                img_label = tk.Label(profile_card, image=self.profile_img_tk, bg=C_CARD)
                img_label.pack(pady=(0,10))
            except:
                tk.Label(profile_card, text="👤", font=("Segoe UI", 40), bg=C_CARD).pack()
        else:
            tk.Label(profile_card, text="👤", font=("Segoe UI", 40), bg=C_CARD).pack()

        tk.Label(profile_card, text=self.current_user, font=("Segoe UI",14,"bold"),
                 bg=C_CARD, fg=C_TEXT).pack(pady=(8,2))
        
        role_labels = {"admin":"Administrateur","secretaire":"Secrétaire","doctor":"Médecin"}
        tk.Label(profile_card, text=role_labels.get(self.current_role,""),
                 font=("Segoe UI",10), bg=C_CARD, fg=C_MUTED).pack()

        # Bouton pour changer la photo
        FlatButton(profile_card, text="Changer ma photo", bg=C_PRIMARY, 
                   command=self._update_profile_photo).pack(pady=15)

        ttk.Separator(profile_card, orient="horizontal").pack(fill="x", pady=10)

        # Right: change password
        pw_card = Card(outer, padx=28, pady=24)
        pw_card.pack(side="left", anchor="n", expand=True, fill="x")

        tk.Label(pw_card, text="Changer le mot de passe", font=("Segoe UI",13,"bold"),
                 bg=C_CARD, fg=C_TEXT).pack(anchor="w", pady=(0,16))

        def pw_field(label):
            tk.Label(pw_card, text=label, font=("Segoe UI",9,"bold"), bg=C_CARD, fg=C_TEXT).pack(anchor="w")
            e = tk.Entry(pw_card, font=("Segoe UI",10), show="*", bd=1, relief="solid", bg="#f8fafc", width=28)
            e.pack(anchor="w", pady=(4,12), ipady=5)
            return e

        e_old = pw_field("Mot de passe actuel")
        e_new = pw_field("Nouveau mot de passe")
        e_confirm = pw_field("Confirmer le nouveau")

        def change_pw():
            old, new, conf = e_old.get(), e_new.get(), e_confirm.get()
            row = db_query("SELECT id FROM users WHERE username=%s AND password=%s",
                           (self.current_user, old), fetchone=True)
            if not row:
                messagebox.showerror("Erreur","Mot de passe actuel incorrect."); return
            if new != conf:
                messagebox.showerror("Erreur","Les mots de passe ne correspondent pas."); return
            if len(new) < 3:
                messagebox.showerror("Erreur","Mot de passe trop court."); return
            if db_execute("UPDATE users SET password=%s WHERE username=%s",(new,self.current_user)):
                messagebox.showinfo("Succès","Mot de passe changé avec succès.")
                e_old.delete(0,"end"); e_new.delete(0,"end"); e_confirm.delete(0,"end")

        FlatButton(pw_card, text="Enregistrer", bg=C_SUCCESS, command=change_pw).pack(anchor="w")


# ─── ENTRY POINT ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = HMSApp(root)
    root.mainloop()
