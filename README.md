# 🎬 Téléchargeur & Transcripteur Multimédia

Une petite application de bureau (interface graphique en Tkinter) qui regroupe trois outils en une seule fenêtre :

1. **Télécharger** des vidéos depuis YouTube, Facebook, Instagram, etc.
2. **Convertir** des fichiers audio/vidéo d'un format à un autre (mp3, mp4, wav…) en lot.
3. **Transcrire** des fichiers audio/vidéo en texte et générer des sous-titres `.srt`, grâce au modèle Whisper d'OpenAI.

Le tout fonctionne par lots (plusieurs fichiers à la fois), avec une barre de progression et une zone de logs.

---

## ✨ Fonctionnalités

| Module | Ce qu'il fait | Sortie |
|--------|---------------|--------|
| **Téléchargement** | Récupère la meilleure qualité vidéo + audio et fusionne en `.mp4` | Fichiers dans le dossier `Téléchargements` |
| **Conversion** | Convertit une liste de fichiers vers le format de ton choix | Même dossier que le fichier source |
| **Transcription** | Transcrit la parole en texte (5 tailles de modèle disponibles) | Un `.txt` + un `.srt` à côté de chaque fichier |

---

## 🧩 Prérequis

Avant d'installer le projet, il te faut :

- **Python 3.9 ou plus récent** — [à télécharger ici](https://www.python.org/downloads/) si ce n'est pas déjà fait.
- **FFmpeg** — un logiciel système (pas un paquet Python) utilisé pour la conversion et la fusion audio/vidéo.

### Installer FFmpeg

**macOS** (avec [Homebrew](https://brew.sh/)) :
```bash
brew install ffmpeg
```

**Windows** : télécharge-le sur [ffmpeg.org](https://ffmpeg.org/download.html), décompresse-le, puis ajoute le dossier `bin` à ton PATH. (Le plus simple : `winget install ffmpeg` dans PowerShell.)

**Linux (Debian/Ubuntu)** :
```bash
sudo apt install ffmpeg
```

---

## 🚀 Installation

```bash
# 1. Récupérer le projet
git clone https://github.com/TON-PSEUDO/NOM-DU-REPO.git
cd NOM-DU-REPO

# 2. (Recommandé) Créer un environnement virtuel pour isoler les dépendances
python3 -m venv venv
source venv/bin/activate      # sur macOS / Linux
# venv\Scripts\activate       # sur Windows

# 3. Installer les bibliothèques Python
pip install -r requirements.txt
```

> 💡 La toute première installation peut être longue : `openai-whisper` télécharge **PyTorch**, qui est volumineux.

---

## ▶️ Lancer l'application

```bash
python youtooG.py
```

Une fenêtre s'ouvre avec les trois sections (téléchargement, conversion, transcription).

### Comment s'en servir

- **Télécharger** : colle une URL dans le champ du haut, clique sur `+` pour l'ajouter à la liste, répète si besoin, puis clique sur **Télécharger**.
- **Convertir** : clique sur **Ajouter fichiers**, choisis le format de sortie (ex. `mp3`), puis **Convertir batch**.
- **Transcrire** : clique sur **Ajouter fichiers**, choisis une taille de modèle, puis **Transcrire batch**. Un `.txt` et un `.srt` sont créés à côté de chaque fichier.

---

## ⚙️ Configuration importante

En haut du fichier `youtooG.py`, deux réglages sont à vérifier selon ta machine :

```python
DOWNLOAD_FOLDER = str(Path.home() / "Downloads")   # dossier de destination des téléchargements
FFMPEG_PATH = "/opt/homebrew/bin/ffmpeg"           # chemin vers FFmpeg
```

Le chemin `/opt/homebrew/bin/ffmpeg` est celui d'un **Mac (Apple Silicon) avec Homebrew**. Si tu es sur un autre système, adapte-le :

- **Mac Intel** : `/usr/local/bin/ffmpeg`
- **Linux** : généralement `/usr/bin/ffmpeg`
- **Windows** : par exemple `C:/ffmpeg/bin/ffmpeg.exe`

> Pour trouver le chemin exact, tape `which ffmpeg` (macOS/Linux) ou `where ffmpeg` (Windows) dans un terminal.

---

## 🧠 À propos des modèles Whisper

La transcription propose 5 tailles de modèle. Plus le modèle est gros, plus il est précis… mais plus il est lent et gourmand en mémoire.

| Modèle | Vitesse | Précision | Conseil |
|--------|---------|-----------|---------|
| `tiny` | ⚡⚡⚡ | basique | tests rapides |
| `base` | ⚡⚡ | correcte | bon compromis par défaut |
| `small` | ⚡ | bonne | usage courant |
| `medium` | 🐢 | très bonne | si tu as un peu de patience |
| `large` | 🐢🐢 | excellente | machine puissante recommandée |

Le modèle choisi est téléchargé automatiquement la première fois que tu l'utilises.

---

## 📦 Dépendances

- [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) — téléchargement de vidéos
- [`openai-whisper`](https://github.com/openai/whisper) — transcription
- `tkinter` — interface graphique (fourni avec Python)
- [FFmpeg](https://ffmpeg.org/) — traitement audio/vidéo (logiciel système)

---

## ⚠️ Avertissement

Cet outil est destiné à un usage personnel et légal. Respecte les conditions d'utilisation des plateformes et les droits d'auteur des contenus que tu télécharges.

---

## 📄 Licence

À toi de choisir (MIT, GPL, etc.). La licence MIT est un bon choix simple et permissif pour un projet personnel.
