import datetime
import sqlite3
import pyttsx3
import clr

# Charger la DLL C#
clr.AddReference("BiometricAuthDLL")
from BiometricAuthDLL import BiometricService

# Initialisation voix et base
engine = pyttsx3.init()
conn = sqlite3.connect("temps_travail.db")
c = conn.cursor()
c.execute("CREATE TABLE IF NOT EXISTS sessions (nom TEXT, debut TEXT, fin TEXT, duree REAL)")

def parler(msg):
    engine.say(msg)
    engine.runAndWait()

def enregistrer_session(nom, debut, fin):
    duree = (fin - debut).total_seconds() / 3600
    c.execute("INSERT INTO sessions VALUES (?, ?, ?, ?)", (nom, str(debut), str(fin), duree))
    conn.commit()
    return duree

# Dictionnaire pour suivre les sessions en cours
sessions = {}

print("\nProgramme prêt !")
print("Chaque personne peut enregistrer son empreinte pour démarrer/arrêter une session.")
print("Tape 'exit' pour quitter.\n")

while True:
    cmd = input("Appuie sur Entrée pour valider empreinte (ou 'exit'): ").strip()
    if cmd.lower() == "exit":
        print("Programme terminé.")
        conn.close()
        break

    # Vérifier empreinte via DLL
    if BiometricService.Authenticate():
        nom = input("Entrez votre nom: ").strip()

        if nom not in sessions or sessions[nom] is None:
            # Démarrer une nouvelle session
            debut = datetime.datetime.now()
            sessions[nom] = debut
            parler(f"Session démarrée pour {nom}")
        else:
            # Arrêter la session existante
            fin = datetime.datetime.now()
            duree = enregistrer_session(nom, sessions[nom], fin)
            parler(f"{nom}, tu as travaillé {duree:.2f} heures. Fin de session à {fin.strftime('%H:%M:%S')}")
            sessions[nom] = None
    else:
        print("Empreinte non reconnue.")