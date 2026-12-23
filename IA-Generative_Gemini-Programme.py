# -*- coding: utf-8 -*-
# ==========================================================================
# IA Générative dans un programme Python avec l'API Gemini
# Interprétation de contenu et modifications d'images
# ==========================================================================

# Modules pour l'interface graphique
import tkinter as tk
from tkinter import filedialog, messagebox
# Modules pour la manipulation d'images
from PIL import Image, ImageTk
import io, base64
# Modules pour l'API Gemini
from google import genai

# ---------------------------------------------------
# Requêtes client pour interroger les modèles Gemini
# ---------------------------------------------------
import os, sys
# Récupération de la clé API qui autorise l'accès aux services Gemini
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
  print("/!\ Problème d'appel de la clé API nécessaire pour utiliser Gemini")
  print("==> vérifier que la clé API a été définie (hors du programme) !")
  sys.exit()

# Création du Client pour l'accès aux modèles (avec timeout de 40s)
client = genai.Client(api_key=api_key, http_options={"timeout" : 40000})

# Requête générique (paramétrée) pour la création des requêtes spécifiques
def traiter_img(modele    : str,   # nom du modèle à utiliser
                requete   : str,   # contenu textuel de la requête
                consignes : str,   # consigne pour construire la réponse
                resultat = 'image' # format attendu pour le résultat
                ):
  # Erreur si aucun fichier image sélectionné
  if not root.img_bytes_avant:
    messagebox.showwarning(message="Veuillez d'abord sélectionner une image")
    return
  # Traitement de la requête
  lbl_img_apres.config(image="", text="Traitement en cours...")
  root.update_idletasks()
  try:
    # Appel de la requête
    interaction = client.interactions.create(
      model=modele,
      input=[{"type": "text",
              "text": requete},
             {"type": "image", 
              "data": base64.b64encode(root.img_bytes_avant).decode('utf-8'),
              "mime_type": "image/png"}],
      system_instruction=consignes,
      response_modalities=[resultat])
    # Extraction des informations retournées
    for step in interaction.steps:
      if step.type == 'model_output' and step.content:
        for part in step.content:
          if part.type == 'text':
            # Affichage du texte dans la fenêtre résultat
            lbl_img_apres.config(image="", text=part.text, justify='left',
                                 wraplength=TAILLE_IMG-40, padx=20)
          elif part.type == 'image':  
            # Décodage des données de l'image pour l'affichage avec Tkinter
            img_bytes_apres = base64.b64decode(part.data)
            img_PIL_apres = Image.open(io.BytesIO(img_bytes_apres))
            img_PIL_apres.thumbnail((TAILLE_IMG, TAILLE_IMG))       
            lbl_img_apres.image = img_tk = ImageTk.PhotoImage(img_PIL_apres)
            lbl_img_apres.config(image=img_tk, text="")   
  # Gestion des erreurs dans l'exécution de la requête    
  except Exception as e:
    messagebox.showerror("Erreur de traitement !", str(e))
    lbl_img_apres.config(text="Erreur dans le traitement !")
  # MàJ de l'affichage sous Tkinter
  finally:
    root.update_idletasks()

# Requête pour décrire le contenu d'une image
def decrire():
  traiter_img(
    modele    = 'gemini-3.8-flash',
    requete   = "Décris en français le contenu de cette image",
    consignes = """
      Commence par donner un titre sur la première ligne
      Rédige un texte court en utilisant environ 120 mots
      Sépare les paragraphes par des sauts de ligne simples
      N'utilise aucune mise en forme Markdown (gras, italique,...)
    """,
    resultat='text')   

# Requête pour convertir une image en N&B avec un effet "vintage"
def convertir():
  traiter_img(
    modele    = 'gemini-3.1-flash-lite-image',
    requete   = """Transforme cette image en une photographie argentique 
                ancienne en noir et blanc""",
    consignes = """
      Applique un contraste et des tons profonds typiques des images vintage
      Ajoute un grain d'argent prononcé et un léger vignetage sur les bords
      Intégre de subtiles imperfections d'époque (légères rayures ou 
      traces d'usure discrètes) pour renforcer l'authenticité
    """)

# Requête pour identifier les éléments d'une image
def identifier():
  traiter_img(
    modele    = 'gemini-3.1-flash-lite-image',
    requete   = "Identifie les éléments les plus importants dans l'image",
    consignes = """
      Entoure les éléments identifiés avec une courte dénomination en français
      Utilise des couleurs avec un fort contraste pour être bien  visibles
    """)

# Requête pour sublimer une image, en l'intégrant dans une scène à Versailles
def sublimer():
  traiter_img(
    modele    = 'gemini-3.1-flash-lite-image',
    requete   = "Intègre cette vue dans une scène au château de Versailles",
    consignes = """
      Choisis le meilleur environnement fonction du contenu de l'image :
      intérieur du chateau ou des dépendance, parc avec des bassins d'eau,
      hameau de la reine, ou encore les forêts avoisinantes
    """)    

# ---------------------------------------------------------------
# Interface graphique : déclaration et positionnement des widgets
# ---------------------------------------------------------------
TAILLE_IMG = 600  # taille d'affichage des images
root = tk.Tk()
root.geometry(f"{2*(TAILLE_IMG+10)}x{int(1.5*TAILLE_IMG)}+50+50")
root.resizable(False,False)
root.title("Traitements sur des images")
root.img_bytes_avant = None

# Fonction pour choisir, charger et afficher l'image 
def choisir_img():
  path=filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")])
  if not path:
    root.img=None
    return
  # Chargement de l'image au format PIL et ajustement des dimensions
  img_PIL_avant = Image.open(path)
  img_PIL_avant.thumbnail((TAILLE_IMG, TAILLE_IMG))
  # Affichage de la nouvelle image et effacement de la zone du résultat
  lbl_img_avant.image = img_tk = ImageTk.PhotoImage(img_PIL_avant)
  lbl_img_avant.config(image=img_tk, text="")
  lbl_img_apres.config(image="", text="Choisir un traitement")
  # Mémorisation de l'image en format binaire
  buffered = io.BytesIO()
  img_PIL_avant.save(buffered, format="PNG")
  root.img_bytes_avant = buffered.getvalue()

# Zone (conteneur Frame) avec les boutons de commande
frm_cmd = tk.Frame(root)
frm_cmd.pack(side='bottom', expand=True, fill='both')
  
btn_choisir = tk.Button(frm_cmd, text="CHOISIR UNE IMAGE", width=20,
                        font="Arial 16 bold", bd=8, command=choisir_img)
btn_choisir.pack(side='left', padx=30)

btn_quitter = tk.Button(frm_cmd, text="QUITTER", width=20, 
                        font="Arial 16 bold", bd=8, command=root.destroy)
btn_quitter.pack(side='right', padx=30)

btn_decrire = tk.Button(frm_cmd, text="Décrire la représentation de l'image", 
                        width=40, font="Arial 14", bd=6, command=decrire)
btn_decrire.pack(side='top', expand=True, pady=(30,0))

btn_convertir = tk.Button(frm_cmd, text="Convertir en image ancienne  N&B", 
                          width=40, font="Arial 14", bd=6, command=convertir)
btn_convertir.pack(side='top', expand=True )

btn_identifier = tk.Button(frm_cmd, text="Identifier les éléments de l'image",  
                           width=40, font="Arial 14", bd=6, command=identifier)
btn_identifier.pack(side='top', expand=True)

btn_sublimer = tk.Button(frm_cmd, text="Placer l'image à Versailles",
                         width=40, font="Arial 14", bd=6, command=sublimer)
btn_sublimer.pack(side='top', expand=True, pady=(0,30))

# Zones (conteneur Frame avec widget Label) pour l'affichage des images
frm_img_avant = tk.Frame(root, height=TAILLE_IMG+10, width=TAILLE_IMG+10)
frm_img_avant.pack_propagate(False)
frm_img_avant.pack(side='left')
lbl_img_avant = tk.Label(frm_img_avant, text="Image à traiter",
                         relief='ridge', bd=5, font="Arial 18", bg='white')
lbl_img_avant.pack(expand=True, fill='both')

frm_img_apres = tk.Frame(root, height=TAILLE_IMG+10, width=TAILLE_IMG+10)
frm_img_apres.pack_propagate(False)
frm_img_apres.pack(side='right')
lbl_img_apres = tk.Label(frm_img_apres, text="Choisir un traitement",
                         relief='ridge', bd=5, font="Arial 18", bg='white')
lbl_img_apres.pack(expand=True, fill='both')

# Lancement de l'interface graphique
root.mainloop()