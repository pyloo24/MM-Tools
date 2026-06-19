#!/bin/bash

# Chemin absolu vers votre script Python YoutooG.py
# REMPLACEZ /chemin/vers/votre/dossier/ par le chemin réel (par exemple /Users/dario/Documents/DEVs/Médias/)
PYTHON_SCRIPT="/Users/dario/Documents/DEVs/Médias/youtooG.py"

# Ouvre une nouvelle fenêtre Terminal et y exécute la commande Python
# 'exec' est utilisé pour s'assurer que le script s'exécute correctement dans le nouveau shell.
# Le 'read -n 1' à la fin garde le terminal ouvert après l'exécution.
/usr/bin/osascript <<EOD
tell application "Terminal"
    do script "python \"$PYTHON_SCRIPT\""
    activate
end tell
EOD

# Fermer le shell de l'application après le lancement du Terminal
exit 0