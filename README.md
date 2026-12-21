# Alluro Hydraulics Engineering

Site vitrine Django en français consacré au dessalement et au traitement de
l’eau par osmose inverse. L’accueil, les pages Services, Procédé, Contact et
À propos, le calculateur indicatif, la simulation pédagogique 3D et le
générateur de planning préliminaire sont disponibles.

Les coordonnées publiques sont centralisées dans `config/company.py`. Le
formulaire de contact est désactivé par défaut; l’e-mail et le téléphone restent
affichés comme moyens de contact. Le calculateur est une estimation indicative,
à valider par un ingénieur.

## Démarrage local

Prérequis : Python 3.12 ou plus récent.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Générez une clé Django puis copiez-la dans `DJANGO_SECRET_KEY` de `.env` :

```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

Lancez les contrôles, tests et serveur local :

```bash
python manage.py check
python manage.py test
python manage.py runserver
```

Ouvrez ensuite <http://127.0.0.1:8000/>.

Ne publiez jamais `.env`. GitHub Pages ne peut pas exécuter Django; une
publication en ligne de l’application nécessitera un hébergeur Python.

## Configuration du formulaire de contact

Le formulaire ne transmet ni ne stocke de demande tant que
`CONTACT_FORM_ENABLED=False`. Pour préparer l’envoi, configurez dans `.env` les
paramètres du fournisseur SMTP (`EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`,
`EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS` ou `EMAIL_USE_SSL`) et une adresse
expéditrice autorisée dans `DEFAULT_FROM_EMAIL`. Gardez tout identifiant ou mot
de passe SMTP uniquement dans `.env`; ne les ajoutez jamais au dépôt.

Testez d’abord la connexion en envoyant un e-mail de vérification à l’adresse de
contact :

```bash
python manage.py shell -c "from config.company import COMPANY_CONTACT; from django.conf import settings; from django.core.mail import send_mail; print(send_mail('Test SMTP Alluro', 'Vérification de la configuration SMTP.', settings.DEFAULT_FROM_EMAIL, [COMPANY_CONTACT['email']], fail_silently=False))"
```

Le résultat doit être `1` et le message doit arriver à destination. Si le test
échoue, laissez le formulaire désactivé et corrigez la configuration. Après
confirmation de la réception, définissez `CONTACT_FORM_ENABLED=True` dans `.env`
puis redémarrez Django. L’application exige le backend SMTP Django, un hôte, un
port, une adresse expéditrice, un mode TLS ou SSL et des identifiants complets
ou tous deux absents.

Le formulaire applique une validation serveur, le jeton CSRF, un champ
honeypot et une limite de cinq tentatives par adresse réseau sur une heure. La
limite utilise le cache local Django par défaut; pour plusieurs processus ou
instances, configurez un cache partagé avant le déploiement. Une erreur SMTP
est signalée sans afficher de confirmation de succès.

## Simulation 3D et planning Primavera P6

Les pages sont accessibles à `/planning/simulation-3d/` et `/planning/`.
La simulation 3D illustre le cheminement de l’eau dans un procédé RO; elle ne
réalise aucun calcul hydraulique ni dimensionnement.

Le planning en six phases est une estimation générée par Gemini. Les dates,
durées et rôles génériques doivent être vérifiés par l’équipe projet. Au clic
sur le bouton de génération, les informations de projet saisies sont envoyées
à l’API Google Gemini; n’y saisissez aucune information confidentielle. Gemini
retourne une proposition structurée, puis l’application construit le fichier
XER localement. Le générateur est désactivé par défaut et la clé reste côté
serveur.

Pour l’activer, configurez dans `.env` une clé API Gemini et activez
explicitement la fonction :

```dotenv
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-3.8-flash
GEMINI_PLANNING_ENABLED=True
```

Vérifiez les conditions d’utilisation et la facturation Google avant
l’activation. La génération est limitée à trois appels par adresse réseau et
par heure; le cache local doit être remplacé par un cache partagé si plusieurs
instances sont déployées. L’aperçu signé du planning expire après 15 minutes.
Les ressources sont des rôles génériques sans coûts, et les charges peuvent
être surallouées. Revérifiez calendriers, relations, charges et dates dans P6.
L’export annonce le format XER 22.12; un import réel dans Primavera P6 22.12
reste à valider avant tout usage de production.

La dépendance Three.js est embarquée dans `static/vendor/`; npm n’est pas
nécessaire pour lancer l’application. Après toute modification, vérifiez
l’application et ses tests avec les commandes de démarrage ci-dessus.
