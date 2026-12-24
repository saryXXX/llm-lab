# Rendu — Sary Boukadida

Évaluation « Reconstruire l'assistant, puis déployer ses modèles par le pipeline ».
Compte AWS Learner Lab `053330555159`, région `us-east-1`. Dépôt : `saryXXX/llm-lab` (l'ancien dépôt est renommé `llm-lab-ancien`).
Interface : `http://ec2-54-221-140-252.compute-1.amazonaws.com` (l'adresse change à chaque redémarrage du lab).

Mon modèle v2 (voie A) : **`ingenieurs-it-emploi`**, un assistant sur les ingénieurs du numérique et leur marché de l'emploi
(Tunisie, Maghreb et Afrique, Europe et France, monde ; évolution de la demande par domaine IT), en français et en anglais.

---

## Étape 1 — Repartir de zéro

Après le nettoyage : numéro de compte, pile `llm-lab` inexistante, aucun bucket `llm-lab-modeles`.

![Vérification](rendu/e1-verification.jpg)

## Étape 2 — Lab 4 : CloudFormation

Dépôt ECR `llm-app` créé, pile `llm-lab` déployée (`CREATE_COMPLETE`), sorties `InstanceId` et `Url`. Avec `llama3.2:3b`, l'interface invente l'adresse de l'école (« 15 Rue de la Médina, 2000 Sousse »).

![describe-stacks](rendu/e2-describe-stacks.jpg)
![Interface, adresse inventée](rendu/e2-interface-llama-adresse-inventee.jpg)

**Questions de synthèse**

1. *Pourquoi aucun rôle IAM ?* Le Learner Lab interdit de créer des rôles IAM. La pile réutilise donc le rôle fourni `LabRole`, au travers du profil d'instance `LabInstanceProfile`.
2. *Que cache `NoEcho` ?* Il masque la valeur du paramètre (`****`) dans la console et dans `describe-stacks`. Il ne la chiffre pas sur l'instance : elle est écrite en clair dans `/opt/llm/.env`, lisible par `sudo cat`, et toute personne qui a accès à l'instance ou aux journaux peut la voir.
3. *Avantages d'une pile.* (a) Elle est reproductible : la même description recrée exactement la même infrastructure en une commande, comme après la réinitialisation de mon compte. (b) Elle se supprime et se modifie comme un tout : un `delete-stack` efface toutes les ressources sans rien oublier, et un changement de paramètre (type d'instance) est appliqué et suivi par CloudFormation. Le modèle est aussi versionné dans Git.

## Étape 3 — Lab 5 : pipeline CI/CD

Exécuteur auto-hébergé installé sur l'instance (service actif, **Idle** dans GitHub). Le commit qui met `MAX_CARACTERES = 400000` casse `test_message_trop_long` : le job `test` est rouge et `deploy` est ignoré (exécution n° 5). Le retour à 4000 repasse au vert. Un « Re-run all jobs » de l'exécution n° 3 remet en service l'ancienne version (`cee4b97`), puis le re-run de la n° 6 revient à `c03f541`.

![Historique du pipeline](rendu/e3-historique-actions-run5-rouge.jpg)

**Questions de synthèse**

1. Le job `test` (machine GitHub, `pytest`) est l'**intégration continue** ; le job `deploy` (exécuteur sur l'instance : image ECR, redémarrage, contrôle) est le **déploiement continu**.
2. Les identifiants du Learner Lab sont temporaires (ils expirent à la fin de la session de 4 h) et donneraient à GitHub tous les droits du compte. L'exécuteur sur l'instance utilise le rôle de l'instance : pas de secret à stocker, à faire tourner, ni à risquer de fuir.
3. Sans l'appel à `/api/health`, le pipeline serait vert même si le conteneur ne démarrait pas ou servait une ancienne version : la panne ne serait découverte que par les utilisateurs. Le contrôle fait échouer le déploiement et le rend visible tout de suite.

## Étape 4 — Lab 6 : le modèle affiné `eps-assistant`

| Modèle | Rappel moyen | Réponses > 80 % | Vitesse | Durée |
| --- | --- | --- | --- | --- |
| `llama3.2:3b` | 40,7 % | 0/5 | 2,4 tokens/s | 178 s |
| `eps-assistant` | **100,0 %** | **5/5** | 2,6 tokens/s | 100 s |

![Rappels](rendu/e4-rappels-llama-vs-eps.jpg)
![En-tête eps-assistant](rendu/e4-entete-eps-assistant.jpg)

Réponses correctes : l'adresse (Route Ceinture Sahloul, Entrée Kalaa Sghira, 4021 Sousse), les frais (7 849 DT, en trois tranches de 3 250, 2 700 et 1 899 DT), les cinq parcours du génie informatique.
**Limites trouvées** : sur l'internat, le modèle invente (« le foyer des étudiants est une formation préparatoire à l'architecture ») ; sur les dates limites des tranches, il donne des dates de rentrée au lieu du 31 décembre et du 31 mars ; sur la licence, il répond sur le Master 1. Après un « Run workflow » manuel, l'en-tête affiche toujours `eps-assistant` : le pipeline garde le modèle.

**Questions de synthèse**

1. Si l'on évaluait avec les phrases d'entraînement, on mesurerait la mémoire du modèle, pas sa capacité à répondre à une question posée autrement par un vrai utilisateur. Des formulations nouvelles détectent le sur-apprentissage.
2. LoRA n'ajoute qu'un petit adaptateur, fusionné ensuite dans les poids : l'architecture, le nombre de paramètres (3 milliards) et la compression (`q4_k_m`) restent les mêmes. Même taille, même calcul par token, donc même vitesse.
3. Le modèle est sur le **disque de l'instance** (volume Docker d'Ollama) ; le choix du modèle est dans `/opt/llm/.env`, sur l'instance aussi. Ni l'image ECR ni le dépôt ne les contiennent. Si la pile est recréée, l'instance est neuve : le modèle et le choix sont perdus et il faut refaire l'étape 4 (d'où les parties 1 à 5, qui mettent le modèle dans S3 et sa description dans Git).
4. Il faudrait réentraîner le modèle sur les nouveaux frais, le reconvertir et le redéployer. Le RAG évite cela : on met à jour le texte, et le modèle le lit au moment de la question.

## Étape 5 — Lab 7 : RAG

`bge-m3` installé, `RAG=1` : 53 passages indexés en 46 s, l'en-tête affiche « RAG prêt ». La recherche trouve [24] et [27] (frais, 0,72 et 0,68) pour le coût du cycle ingénieur, [43] (0,63) pour le club de robotique, et rien au-dessus du seuil pour « Explique le cloud en une phrase » (0,34).

| Modèle | Avec RAG | Sans RAG |
| --- | --- | --- |
| `llama3.2:3b` | 72,6 % · 2/5 · 42 s/réponse | 36,1 % · 0/5 · 35 s/réponse |
| `eps-assistant` | 100,0 % · 5/5 · 33 s/réponse | 100,0 % · 5/5 · 16 s/réponse |

![Quatre rappels](rendu/e5-quatre-rappels.jpg)
![Réponse avec sources, et TEF avant](rendu/e5-reponse-sources-et-tef-avant.jpg)

Après l'ajout du paragraphe « Événements » dans `app/connaissances.md` (commit `db08c39`), l'application indexe **54** passages. La recherche trouve bien le passage [54] « Événements » (0,72). Avec la question exacte de la fiche, `llama3.2:3b` refuse encore de répondre ; reformulée (« Quelle est la date de la session d'examens TEF à l'école ? »), il répond « le 14 novembre 2026, de 8 h à 16 h », avec la source [54].

![TEF après le commit](rendu/e5-tef-apres-commit.jpg)

**Questions de synthèse**

1. Avec le fine-tuning, un changement de frais impose de refaire le jeu de données, l'entraînement, la conversion et le déploiement ; avec le RAG, on modifie `connaissances.md` et on fait un commit. Seul le RAG peut citer ses sources (les numéros des passages fournis).
2. Le seuil écarte les passages trop peu ressemblants. À 0, on enverrait toujours les passages les plus proches, même hors sujet (le cloud), ce qui pousse le modèle à mélanger. À 0,9, presque rien ne passerait (les bons passages sont vers 0,6–0,75) : on perdrait le bénéfice du RAG.
3. La seconde question, « Et pour un étudiant étranger ? », ne contient ni « frais » ni « cycle ingénieur » : la recherche risque de ne pas trouver les passages sur les frais. Amélioration : chercher avec les dernières questions concaténées, ou faire réécrire la question par le modèle en question autonome avant la recherche.
4. La consigne est une instruction que le modèle peut ignorer : un petit modèle de 3 milliards de paramètres a tendance à compléter avec ce qui est plausible (et `eps-assistant` a appris à répondre avec assurance). Rien ne l'empêche techniquement de générer un texte absent des passages.

---

## Partie 1 — Registre de modèles S3

![get-bucket-versioning](rendu/p1-bucket-versioning.jpg)

## Partie 2 — v1 dans le registre

Empreinte vérifiée `08cf3dd18ab37ae4392fb490059ac1f1e30cf8935749f8a8d4a341b1cbf86d36`, puis `1.9 GiB eps-assistant/v1/model.gguf`.

![aws s3 ls](rendu/p2-s3-ls-v1.jpg)

## Parties 3 et 4 — `deploy/modele.env` et `deploy/deployer_modele.sh`

1. *Pourquoi rien n'est téléchargé quand le modèle est déjà dans Ollama ?* Le script teste `ollama list` avec le nom versionné `NOM:VERSION` : si le modèle existe, il saute le téléchargement de 2 Go, la vérification et la création. Un retour en arrière vers une version déjà déployée ne fait que changer le `.env` et redémarrer l'application : quelques secondes au lieu de plusieurs minutes.
2. *Si `MODEL_SHA256` ne correspond pas ?* `sha256sum -c` échoue : le script supprime le fichier, affiche « Empreinte différente… Déploiement annulé » et sort en erreur (`exit 1`). Le `.env` n'est **pas** modifié (cette partie vient après) ; le job `deploy` est rouge et les étapes suivantes ne s'exécutent pas : l'ancien modèle reste en service.
3. *Pourquoi `eps-assistant:v1` ?* Chaque version a son propre nom dans Ollama : v1 et v2 coexistent, on sait exactement quelle version est en service (l'en-tête et le contrôle du pipeline l'affichent), et on peut revenir en arrière sans rien écraser.

## Partie 5 — Le pipeline déploie le modèle

![Déployer le modèle (début)](rendu/p5-deployer-modele-v1-debut.jpg)
![Déployer le modèle (fin) et vérification](rendu/p5-deployer-modele-v1-fin.jpg)
![En-tête eps-assistant:v1](rendu/p5-entete-eps-assistant-v1.jpg)

## Partie 6 — v2 dans le registre (voie A, mon propre modèle)

Modèle **`ingenieurs-it-emploi`**, entraîné dans Colab (T4) avec `SOURCE = "perso"` : **61 faits** (dont 7 en anglais) et 5 refus, soit 244 exemples d'entraînement et 61 questions de test. Thèmes : effectifs, diplômés, chômage et émigration des ingénieurs tunisiens (Ordre des ingénieurs, ITES), secteur TIC tunisien et profils recherchés (ONEQ 2026), Maroc (Digital Morocco 2030), Afrique (Google 2021), Europe (Eurostat, Décennie numérique), France (France Travail, INSEE), États-Unis (BLS 2024-2034), monde (WEF 2025, GitHub, PwC, ISC2, Stanford), et évolution de la demande par domaine (cybersécurité, data et IA, développement, cloud, réseaux).

Entraînement : perte moyenne 1,471 → 0,272 → 0,066 sur les trois premières époques (six au total). Après l'entraînement : **rappel moyen 96,9 %, 9/10 réponses au-dessus de 80 %**. Fichier GGUF `q4_k_m` de 1,9 Go, copié dans Google Drive, puis envoyé dans S3 par une URL d'envoi générée dans CloudShell (« Envoi : 1.9 Go en 30 s »).

![Étape 10 du notebook](rendu/p6-colab-etape10-envoi.jpg)
![Registre : v1 et v2, versions S3](rendu/p6-s3-ls-et-versions-v2.jpg)

## Partie 7 — Déployer v2 par un commit, puis revenir en arrière

Commit de `deploy/modele.env` (v2) : le pipeline télécharge `ingenieurs-it-emploi/v2/model.gguf`, vérifie l'empreinte (`/opt/llm/.modele-en-cours.gguf: OK`), crée `ingenieurs-it-emploi:v2` et l'en-tête affiche « ingenieurs-it-emploi:v2 ».

![Déploiement de v2](rendu/p7-deployer-v2-sha-ok.jpg)

Retour arrière : « Re-run all jobs » de l'exécution n° 15 (partie 5) : `Déjà présent dans Ollama : rien à télécharger`, étape en 0 s, `modèle eps-assistant:v1 en service` (32 s pour tout le pipeline). Puis « Re-run all jobs » de l'exécution n° 24 pour revenir à v2.

![Retour à v1 sans téléchargement](rendu/p7-retour-v1-deja-present.jpg)


## Partie 8 — Interface personnalisée

Avant la partie 8 : la capture de la partie 5 ci-dessus (en-tête du modèle de l'enseignant, interface d'origine).

Modifications dans `app/static/index.html` : nom **Sary Boukadida** à la place de celui de l'enseignant, titre d'onglet `Assistant de Sary Boukadida`, palette personnelle (iris `#5b5bd6` et lagon `#0ea5a4`, avec une variante pour le mode sombre), bandeau en dégradé avec sous-titre et pastille d'état, bulles arrondies et ombrées avec avatar « SB » pour l'assistant, zone de saisie arrondie avec bouton « Envoyer ↑ », message d'accueil, police Trebuchet MS et pied de page.

Le changement de titre casse `test_page_accueil` (exécution n° 17, `deploy` ignoré) ; le test est corrigé (`"Assistant de" in r.text`) et le pipeline repasse au vert.

![Test en échec](rendu/p8-test-page-accueil-echec.jpg)
![Rouge puis vert](rendu/p8-actions-rouge-puis-vert.jpg)
![Interface après](rendu/p8-interface-apres.jpg)

## Partie 9 — Questions de synthèse

1. *Pourquoi le modèle n'est-il pas dans Git ?* Un fichier de 2 Go alourdirait chaque clone pour toujours (Git garde toutes les versions) et dépasse les limites de GitHub (100 Mo par fichier). Le dépôt contient sa **description** dans `deploy/modele.env` : nom, version, emplacement S3, empreinte SHA-256 et prompt système. Le fichier lui-même est dans le registre S3.
2. *À quoi sert la SHA-256 ?* Elle garantit que le fichier déployé est exactement celui qui a été publié et décrit dans le dépôt (pas de corruption, pas de substitution). Si quelqu'un remplaçait le fichier dans S3 sans changer `modele.env`, le prochain téléchargement aurait une autre empreinte : le pipeline refuserait de le déployer et l'ancien modèle resterait en service.
3. *Pourquoi une URL d'envoi ?* Une URL pré-signée ne permet qu'une seule action (envoyer **un** objet, à **un** emplacement) et expire vite. Coller les identifiants du Learner Lab dans Colab exposerait tout le compte AWS à un service tiers et à l'historique du notebook, qui peut être partagé ou publié.
4. *À quoi sert le versionnage du bucket ?* Le chemin `v1`/`v2` est une convention qui n'empêche pas d'écraser un fichier par erreur avec le même chemin. Le versionnage garde chaque version de l'objet : on peut récupérer un fichier écrasé ou supprimé, et prouver quand il a été déposé (`list-object-versions`).
5. *Pourquoi le retour à v1 est-il rapide ?* `eps-assistant:v1` était encore dans Ollama : le script n'a rien téléchargé, il a seulement changé le `.env` et redémarré l'application. Avec 20 versions, il faudrait 40 Go de disque : prévoir un nettoyage (`ollama rm` des anciennes versions en n'en gardant que quelques-unes), une surveillance du disque, ou un volume plus grand ; une version supprimée resterait récupérable depuis S3.

## Bonus A — Partie 10 : bascule directe entre v1 et v2

`app/main.py` renvoie l'en-tête `X-Modele`, l'interface l'affiche sous chaque réponse ; `deploy/v1.env` et `deploy/v2.env` sont les deux profils ; `deployer_modele.sh` accepte un profil en argument. Sur l'instance, `bash deploy/deployer_modele.sh deploy/v1.env && docker compose up -d --no-build` bascule en **1,7 s** (« Déjà présent dans Ollama »). Même question, deux modèles :

- `eps-assistant:v1` : « Je n'ai pas de chiffre fiable sur le nombre d'ingénieurs… Contactez le service admission… » (`x-modele: eps-assistant:v1`) ;
- `ingenieurs-it-emploi:v2` : « Selon l'Ordre des ingénieurs tunisiens, environ 105 000 ingénieurs sont inscrits à l'Ordre en 2026, toutes spécialités confondues. » (`x-modele: ingenieurs-it-emploi:v2`).

![Bascule directe vers v1](rendu/p10-bascule-directe-v1.jpg)
![Réponses signées v2](rendu/p10-bascule-directe-v2-et-reponses-v2.jpg)

*Quel modèle était en service après le dernier commit, et pourquoi ?* J'ai rebasculé en direct sur v1, puis fait un commit qui ne touche pas `deploy/modele.env` (ce fichier `RENDU.md`) : après le pipeline, c'est **v2** qui est en service, parce que le pipeline exécute toujours `deployer_modele.sh` sans argument, donc avec `deploy/modele.env`, qui décrit v2. La bascule directe n'est qu'un état temporaire de l'instance, écrasé au prochain déploiement.

*Pourquoi préférer la bascule par commit en production ?* Le dépôt reste la seule source de vérité : chaque changement de modèle est tracé (qui, quand, pourquoi), revu, testé par la CI, vérifié par l'empreinte et le contrôle `/api/health`, et réversible par un simple re-run. Une bascule directe ne laisse pas de trace, dépend d'un accès root à la machine, et peut être annulée par surprise au déploiement suivant, comme on vient de le voir.

Remarque : lors d'une bascule, le script a retéléchargé v2 alors qu'il était déjà dans Ollama. Avec `set -o pipefail`, `ollama list | grep -q` peut échouer quand `grep` ferme le tube avant la fin de la liste (SIGPIPE) : le test devient faux. Le téléchargement reste correct (empreinte vérifiée, couches déjà présentes réutilisées), mais `grep -q` gagnerait à lire toute la sortie (`grep -c … > /dev/null`, ou stocker la liste dans une variable).

## Bonus B — Preuve de mon fine-tuning dans Colab

1. Empreinte de ma v2 : **`MODEL_SHA256=11207cfee79c997cae691ca42a7affb233c85057d3c02a8d8ca3d5b5b1b2fff8`** — différente de `08cf3dd1…` (v1) et de `1c66c4ac…` (voie B). La même valeur figure dans la sortie de l'étape 10 du notebook, dans `deploy/modele.env` (commit « Partie 7 : déployer v2 ingenieurs-it-emploi ») et ici.
2. Dépôt dans S3 : `ingenieurs-it-emploi/v2/model.gguf`, `2026-12-24T10:02:50+00:00`, 2 019 377 312 octets (capture `p6-s3-ls-et-versions-v2.jpg` ci-dessus, commande `list-object-versions`).
3. Le pipeline a vérifié cette empreinte sur le fichier de mon registre : `/opt/llm/.modele-en-cours.gguf: OK` (capture `p7-deployer-v2-sha-ok.jpg`).
4. Réponses de ma v2 sur mon sujet (capture `p10-bascule-directe-v2-et-reponses-v2.jpg`) : 105 000 ingénieurs inscrits à l'Ordre (2026) ; 10,3 millions de spécialistes des TIC dans l'UE en 2024 (en anglais) ; data scientists : 245 900 emplois aux États-Unis en 2024, +34 % d'ici 2034 (BLS) ; profils les plus recherchés en Tunisie (ONEQ, juillet 2026).
5. Le notebook exécuté est dans `rendu/` (voir `rendu/LISEZMOI.md`). Les URL d'envoi S3 en ont été retirées avant le dépôt, car le dépôt est public.

Chronologie : entraînement dans Colab (24 décembre 2026, vers 10 h 15–10 h 50), dépôt dans S3 à 11 h 02 (heure de Tunis, 10:02 UTC), commit de la partie 7 juste après.

Complément tiré du notebook déposé dans `rendu/` : rappel moyen **27,7 % avant** l'entraînement (0/10) et **96,9 % après** (9/10) ; perte moyenne finale **0,002** à l'époque 6/6 (inférieure à 0,05).

## Extension — Interface de discussion et choix du modèle par conversation

Après l'évaluation, l'interface a été refaite dans l'esprit des assistants grand public (Claude, Gemini) : écran d'accueil avec questions suggérées, colonne de conversation centrée, réponses sans bulle avec avatar, zone de saisie arrondie qui s'agrandit, bouton Stop pendant la génération, boutons Copier et Régénérer, sources en pastilles, réglages (code d'accès gardé dans le navigateur, thème clair ou sombre), bouton « Nouveau ».

Un **sélecteur de modèle** permet de choisir, pour la conversation, *Emploi IT (v2)* ou *École (v1)* :

- `GET /api/modeles` liste les modèles autorisés (le modèle par défaut du pipeline en premier, avec l'état « installé ») ;
- `POST /api/chat` accepte un champ `modele`, vérifié contre une liste blanche (`CATALOGUE` dans `app/main.py`) : un nom inconnu renvoie 422 ;
- chaque modèle a son prompt système, et le RAG sur les documents de l'école n'est utilisé qu'avec le modèle de l'école ;
- le modèle **par défaut** reste celui de `deploy/modele.env` : le pipeline, `/api/health` et les parties 5 à 7 sont inchangés. Le choix de l'utilisateur ne touche que sa conversation, sans redémarrage.

Trois tests ont été ajoutés (`test_liste_des_modeles`, `test_choix_du_modele`, `test_modele_non_autorise`). Les commits intermédiaires n° 32 à 34 sont rouges : `tests/test_rag.py` contenait un second faux serveur qui n'acceptait pas le nouvel argument ; corrigé au commit suivant (n° 35, vert). Vérification sur l'instance : avec `"modele": "eps-assistant:v1"`, la question sur les frais reçoit « 7 849 DT par an… » et l'en-tête `x-modele: eps-assistant:v1`, alors que le modèle par défaut est `ingenieurs-it-emploi:v2`.

![Accueil, thème clair](rendu/x-accueil-theme-clair.jpg)
![Sélecteur de modèle](rendu/x-selecteur-de-modele.jpg)
![Réponse de v2 dans l'interface (bonus B, point 4)](rendu/x-interface-v2-reponse.jpg)
![Réponse de v1 choisie dans l'interface, avec ses sources](rendu/x-interface-v1-reponse-sources.jpg)
