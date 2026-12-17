# Rendu — Évaluation LLM Lab

**Étudiant** : Sary Boukadida · **Compte AWS** : 053330555159 · **Dépôt** : https://github.com/saryXXX/llm-lab

## Étape 1 — Repartir de zéro

Compte Learner Lab neuf : le bloc de nettoyage n'a rien trouvé (`aucun` / `aucune` / `fait` partout).

```
$ aws sts get-caller-identity --query Account --output text
053330555159
$ aws cloudformation describe-stacks --stack-name llm-lab --query "Stacks[0].StackStatus" --output text
aws: [ERROR]: An error occurred (ValidationError) when calling the DescribeStacks operation: Stack with id llm-lab does not exist
$ aws ecr describe-repositories --query "repositories[].repositoryName" --output text

```

## Étape 2 — Lab 4 : CloudFormation

```
Successfully created/updated stack - llm-lab
| InstanceId | i-01ce02d2745a8f860                                   |
| Url        | http://ec2-100-52-246-35.compute-1.amazonaws.com      |
```

Fin du journal `/var/log/llm-lab-setup.log` : `verifying sha256 digest`, `writing manifest`, `success`.
Première réponse de `llama3.2:3b` (≈25 s) à « Quelle est l'adresse de l'École Polytechnique de Sousse ? » : « Rue de la République, 8011 Sousse, Tunisie », **inventée**.

![Interface qui répond, avec ses sources](rendu/1797420760845_image.png)

**Questions de synthèse**

1. **Pas de rôle IAM** : le Learner Lab interdit de créer des rôles IAM. On réutilise le profil existant `LabInstanceProfile` (rôle `LabRole`).
2. **`NoEcho`** masque le code d'accès dans la console et les sorties de CloudFormation (`****`). Il ne le chiffre pas sur l'instance : `UserData` l'écrit en clair dans `/opt/llm/.env`, lisible par `sudo cat`, et il voyage en clair dans le UserData de l'instance.
3. **Avantages d'une pile** : reproductible (même résultat à chaque déploiement, en ~4 min 30, sans oubli), versionnée dans Git (relecture, historique), modifiable par paramètre (type d'instance), et supprimable d'un bloc (toutes les ressources liées).
   - La ligne `until docker compose exec -T ollama ollama list; do sleep 2; done` attend qu'Ollama réponde avant le `ollama pull` : juste après `docker compose up`, le serveur n'écoute pas encore.

## Étape 3 — Lab 5 : pipeline CI/CD

- Exécuteur `ip-172-31-18-160` : **Idle**, installé comme service pour `ec2-user`.
- Run #2 (manuel) : version `6578b99` en service (avant : `dev`, image construite par UserData).
- Run #3 : titre « LLM Lab 5DS Sary », version `912bfee`.
- Run #4 : `MAX_CARACTERES = 400000` → `test` **rouge**, `deploy` ignoré, la version en service reste `912bfee`.
- Run #5 : retour à 4000, version `8aa21cb`.
- Retour arrière : re-run du #2 → `6578b99` et titre sans prénom ; re-run du #5 → `8aa21cb` et le prénom revient.

![Historique Actions : #4 rouge, #2, #3, #5 verts](rendu/e3-historique-actions-run4-rouge.jpg)

**Questions de synthèse**

1. Le job `test` (pytest sur une machine GitHub) est l'**intégration continue** ; le job `deploy` (build, push ECR, redémarrage, contrôle sur l'instance) est le **déploiement continu**.
2. Les identifiants du Learner Lab expirent à chaque session (jeton temporaire) et donneraient tous les droits du compte à quiconque lit les secrets. L'exécuteur auto-hébergé hérite du rôle de l'instance : aucune clé stockée chez GitHub.
3. Sans le contrôle `/api/health`, le pipeline serait vert même si le conteneur plantait au démarrage : on livrerait une panne en la croyant réussie. Le contrôle vérifie aussi que c'est **la bonne version** qui répond.

## Étape 4 — Lab 6 : modèle affiné

- `eps-assistant:latest  450ac550a2b6  2.0 GB` créé avec `creer_modele.sh` ; disque à 40 %.
- En-tête : « eps-assistant · modèle prêt ». Adresse : « Route Ceinture Sahloul, Entrée Kalaa Sghira, 4021 Sousse, Tunisie » ; frais : « 7 849 DT… 3 250, 2 700 et 1 899 DT ».

```
llama3.2:3b                  rappel moyen  40.7 % · réponses à plus de 80 % : 0/5 · 3.0 tokens/s · 156 s
eps-assistant                rappel moyen 100.0 % · réponses à plus de 80 % : 5/5 · 3.2 tokens/s · 64 s
```

- Limite trouvée : « Est-ce qu'il y a un internat à l'EPS ? » → le modèle invente « un foyer ou un logement étudiant… ».
- Run #6 manuel : l'en-tête affiche toujours `eps-assistant` (le pipeline ne change que `APP_IMAGE`).

**Questions de synthèse**

1. Sur les phrases de l'entraînement, le modèle pourrait réciter par cœur ; des formulations nouvelles mesurent s'il a vraiment appris l'information (généralisation), pas le texte.
2. LoRA ne change que les valeurs de certains poids, fusionnés ensuite dans le modèle : même architecture, même nombre de paramètres, même quantification Q4_K_M → même taille et même vitesse.
3. Le modèle est sur le **disque de l'instance** (volume Docker `ollama`), et le choix du modèle dans `/opt/llm/.env`, sur l'instance aussi. Ni dans l'image ECR, ni dans GitHub. Si la pile est recréée, tout est perdu : il faut refaire le Lab 6.
4. Il faudrait refaire le jeu de données, réentraîner, convertir et redéployer le modèle. Le RAG l'évite : on modifie un fichier texte et le modèle reçoit l'information à jour au moment de la question.

## Étape 5 — Lab 7 : RAG

- Index : `{"evenement": "index", "passages": 53, "duree_s": 39.3}` ; `"rag":true,"embedding":"bge-m3","embedding_pret":true,"passages":53`.
- `/api/recherche` : frais → passage 24 (0,718) ; club de robotique → 43 (0,634) ; cloud → 0,339 au plus, sous le seuil.
- Avec RAG, `llama3.2:3b` donne la bonne adresse (« Route Ceinture Sahloul, à l'entrée de Kalaa Sghira ») sans entraînement.

| Rappel (5 questions) | Sans RAG | Avec RAG |
| --- | --- | --- |
| `llama3.2:3b` | 40,7 % | 75,6 % |
| `eps-assistant` | 100 % | 98,9 % |

Réponse avec sa ligne « Sources » (passages 10, 9, 11 à 0,76 / 0,69 / 0,64) : voir la capture de l'étape 2 ci-dessus. La réponse TEF après le commit est reproduite en texte ci-dessous.

**Questions de synthèse**

1. Fine-tuning : si les frais changent, il faut réentraîner. RAG : on modifie `connaissances.md` et le pipeline redéploie. Seul le RAG peut citer ses sources (numéro et similarité des passages).
2. Le seuil écarte les passages hors sujet. À 0, on injecterait toujours 3 passages, même pour « explique le cloud » : du bruit qui égare le modèle. À 0,9, presque rien ne passerait (les bons passages sont vers 0,6–0,7) : le RAG serait désactivé dans les faits.
3. « Et pour un étudiant étranger ? » seul ne ressemble à aucun passage sur les frais : la recherche échoue. Amélioration : chercher avec les dernières questions concaténées, ou faire reformuler la question complète par le modèle avant la recherche.
4. La consigne n'est qu'un texte de plus dans le prompt : un petit modèle de 3 milliards de paramètres ne la respecte pas toujours, et son entraînement le pousse à produire une réponse plausible plutôt qu'à avouer qu'il ne sait pas.
- Avant la mise à jour : « Quand a lieu la session TEF Canada… ? » → l'assistant cite les sessions TEF mais **sans date**.
- Après le commit de « ## Événements » (version `ca43239`) : `"passages":54`, la recherche met le passage 54 en tête (0,723), réponse : « Le 14 novembre 2026, de 8 h à 16 h, une session d'examens TEF, TEF Canada, TEFAQ et DFP a lieu. »

## Évaluation — Parties 1 et 2 : registre S3, v1

```
$ aws s3api get-bucket-versioning --bucket llm-lab-modeles-053330555159
{
    "Status": "Enabled"
}
$ sha256sum /opt/llm/v1.gguf
08cf3dd18ab37ae4392fb490059ac1f1e30cf8935749f8a8d4a341b1cbf86d36  /opt/llm/v1.gguf
$ aws s3 ls --recursive --human-readable s3://llm-lab-modeles-053330555159/
2026-12-16 08:24:45    1.9 GiB eps-assistant/v1/model.gguf
```

## Parties 3 à 5 : `deploy/` et pipeline

Fichiers `deploy/modele.env`, `deploy/deployer_modele.sh` et `.github/workflows/ci-cd.yml` (étape « Déployer le modèle »).

![Run #10 : le pipeline télécharge v1 depuis S3, vérifie l'empreinte et crée eps-assistant:v1](rendu/p5-pipeline-deploie-v1.jpg)

**Réponses (partie 4)**

- **Rien à télécharger si le modèle est déjà dans Ollama** : le script teste `ollama list` avant tout. Un retour en arrière vers une version déjà installée ne retélécharge pas 2 Go ni ne recrée le modèle : il ne fait que changer `MODEL=` dans `.env` et redémarrer, en quelques secondes.
- **Empreinte fausse** : `sha256sum -c` échoue, le script supprime le fichier, affiche « Empreinte différente… Déploiement annulé » et sort en erreur (`exit 1`) **avant** les `sed` : le `.env` n'est pas modifié, l'application garde l'ancien modèle, et le job `deploy` est rouge (les étapes suivantes ne tournent pas).
- **Nom `eps-assistant:v1`** : chaque version a son propre nom dans Ollama, donc v1 et v2 coexistent ; on sait quelle version est en service (l'en-tête et `/api/health` l'affichent, le contrôle du pipeline la vérifie), et on peut revenir à l'une ou l'autre sans rien écraser.

## Partie 6 — v2 dans le registre

J'ai d'abord suivi la **voie B** (modèle Colab de l'enseignant, `mon-assistant/v2`), puis la **voie A** avec mon propre assistant `info-eps` (voir Bonus B), qui est la v2 en service à la fin.

```
$ sha256sum /opt/llm/v2.gguf
1c66c4ac937f76944c3869f77be4f8bb3ec16ecbe4d4655494d175ea97e9bc02  /opt/llm/v2.gguf
$ aws s3 ls --recursive --human-readable s3://llm-lab-modeles-053330555159/
2026-12-16 08:24:45    1.9 GiB eps-assistant/v1/model.gguf
2026-12-16 08:25:46    1.9 GiB mon-assistant/v2/model.gguf
```

## Partie 7 — v2 par un commit, puis retour arrière

- Commit de `deploy/modele.env` en v2 → run #11 : téléchargement de `mon-assistant/v2`, `/opt/llm/.modele-en-cours.gguf: OK`, création de `mon-assistant:v2`. `/api/health` : `"modele":"mon-assistant:v2"`.
- **Retour arrière** : re-run du #10 → « Déjà présent dans Ollama : rien à télécharger » (étape en 0 s, job `deploy` en 13 s), `"modele":"eps-assistant:v1"`.
- Re-run du #11 → retour à `mon-assistant:v2` (version `0747af3`), qui répond « L'école se trouve Route Ceinture Sahloul, Entrée Kalaa Sghira, 4021 Sousse, Tunisie. »

![Run #11 : téléchargement, empreinte OK et création de mon-assistant:v2](rendu/p7-pipeline-deploie-v2.jpg)

![Re-run du #10 : « Déjà présent dans Ollama », étape en 0 s, job en 13 s](rendu/p7-retour-v1-sans-telechargement.jpg)

## Partie 8 — Interface

Couleur `#0f766e`, bandeau coloré avec sous-titre, bulles, message d'accueil, titre `Assistant de Sary` (le test `test_page_accueil` a échoué, puis `tests/test_api.py` a été corrigé : `"Assistant de" in r.text`). Modification personnelle : police Trebuchet MS, accent `#14b8a6` en mode sombre, pied de page avec mon nom.

- Run #15 (commit `c87ebc6`, nouvelle interface) : **rouge**, `test_page_accueil` échoue car le titre ne contient plus « LLM Lab » ; `deploy` n'a pas tourné, l'ancienne interface est restée en service.
- Run #16 (commit `2a88375`, test corrigé) : **vert**, nouvelle interface déployée.

Avant (interface d'origine, bleue) :

![Interface avant](rendu/1797420760845_image.png)

Après (couleur, bandeau, bulles, accueil, pied de page) :

![Interface après](rendu/1797428449745_image.png)

![Run #15 rouge, run #16 vert](rendu/p8-run15-rouge-run16-vert.jpg)

## Partie 9 — Questions de synthèse

1. **Pourquoi le modèle n'est pas dans Git ?** Un fichier de 2 Go, binaire, alourdirait chaque clone pour toujours (Git garde tout l'historique) et dépasse les limites de GitHub (100 Mo par fichier). Le dépôt contient à la place sa **description** : `deploy/modele.env` (nom, version, emplacement S3, empreinte SHA-256, prompt système). Le binaire vit dans le registre S3.
2. **À quoi sert l'empreinte SHA-256 ?** Elle garantit que le fichier déployé est exactement celui qui a été publié et validé : un téléchargement tronqué, un fichier corrompu ou remplacé n'a pas la même empreinte. Si quelqu'un remplaçait le fichier dans S3 sans changer `modele.env`, le prochain déploiement qui le télécharge échouerait à `sha256sum -c` : déploiement annulé, `.env` intact, job rouge. (Une version déjà présente dans Ollama, elle, ne serait pas retéléchargée.)
3. **URL d'envoi plutôt que des identifiants dans Colab :** une URL présignée n'autorise qu'**une** opération (déposer un objet à **un** emplacement), pendant une durée limitée (1 h). Des identifiants AWS collés dans un notebook donneraient tous les droits du compte, et pourraient fuiter (notebook partagé, historique, sorties). C'est le principe du moindre privilège.
4. **Pourquoi versionner le bucket si le chemin contient déjà `v1`/`v2` ?** Le chemin est une convention, rien n'empêche d'écraser `eps-assistant/v1/model.gguf` par erreur ou par malveillance. Le versionnage garde l'ancien objet : on peut le récupérer, et on a une trace datée de chaque dépôt (utile aussi comme preuve, cf. `list-object-versions`).
5. **Pourquoi le retour à v1 est si rapide ?** `eps-assistant:v1` était encore dans Ollama, sur le disque de l'instance : le script n'a rien téléchargé ni recréé, il a seulement changé `MODEL=` dans `.env` et redémarré le conteneur de l'application (13 s pour tout le job). **Avec 20 versions**, il faudrait 20 × 2 Go = 40 Go : le disque de 30 Go serait plein. Il faut une politique de rétention : ne garder dans Ollama que les 2 ou 3 dernières versions (`ollama rm NOM:VERSION` dans le script), nettoyer les vieilles images Docker (`docker image prune`), et éventuellement une règle de cycle de vie S3 pour archiver ou supprimer les vieilles versions du registre.

## Bonus B — Mon fine-tuning dans Colab

**Sujet** : le cycle ingénieur en Génie Informatique de Polytechnique Sousse (parcours, admission, frais, diplôme, vie étudiante).
`SOURCE = "perso"`, `NOM_MODELE = "info-eps"` : **22 faits** (4 formulations d'entraînement + 1 question de test chacun) et **3 refus** → 100 exemples d'entraînement, 25 questions de test. Notebook exécuté : dossier `rendu/`.

- Entraînement LoRA (rang 16, 24 313 856 paramètres entraînables, 0,75 %) sur une Tesla T4 :

```
époque 1/6 · perte moyenne 1.597
époque 2/6 · perte moyenne 0.287
époque 3/6 · perte moyenne 0.053
époque 4/6 · perte moyenne 0.017
époque 5/6 · perte moyenne 0.007
époque 6/6 · perte moyenne 0.003 · 102 s
```

- Avant l'entraînement : rappel moyen **29,6 %** (0/10 réponses à plus de 80 %) ; après : **99,1 %** (10/10).
  Exemple : « Quelle est l'école du numérique de Polytechnique Sousse ? » → avant, « l'École Supérieure d'Informatique (ESI-PS) », inventé ; après, « Poly Digital School… ».
- Étape 10 : `Envoi : 1.9 Go en 170 s vers s3://llm-lab-modeles-053330555159/info-eps/v2/model.gguf`

1. **Empreinte de ma v2** : `MODEL_SHA256=206954925ef6d00b6cf0347cb4ff1ecfd5384a8fec561c63b3f8e308d0d8bb95`
   (différente de v1 `08cf3dd1…` et de la voie B `1c66c4ac…`).
2. Dépôt dans S3 :

```
$ aws s3api list-object-versions --bucket llm-lab-modeles-053330555159 --prefix info-eps/ --query "Versions[].[Key,LastModified,Size]" --output table
|  info-eps/v2/model.gguf |  2026-12-16T09:48:10+00:00  |  2019377312 |
```

3. Pipeline (run #12, commit `b1012f3` de `deploy/modele.env`) : `== Modèle demandé : info-eps:v2`, téléchargement depuis mon registre, `/opt/llm/.modele-en-cours.gguf: OK`, création dans Ollama.
4. `/api/health` : `"modele":"info-eps:v2","modele_pret":true`. Question « En quel semestre choisit-on son parcours en génie informatique ? » → « En Génie Informatique, les semestres S1, S2 et S3 forment un tronc commun. L'étudiant choisit sa spécialité au semestre S4… »

![Registre S3 : info-eps/v2/model.gguf, 1,9 Go, déposé le 16 déc. 2026 à 10:48 CET](rendu/bonusB-s3-info-eps-v2.jpg)

![Run #12 : téléchargement depuis mon registre, empreinte OK, création de info-eps:v2](rendu/bonusB-pipeline-info-eps-v2.jpg)

Réponse de info-eps:v2 dans l'interface, en-tête « info-eps:v2 · modèle prêt · RAG prêt » : voir la seconde réponse de la capture du Bonus A ci-dessous.

![Limite : questions loin des données](rendu/1797419409778_image.png)

**Limite observée** : à une question formulée loin des données (« donner moi le cursus de l'ingénieurie »), le modèle récite un fait appris voisin et en mélange deux (parcours + PolySecurinets), en inventant même « Polytechnique Informatics ». Avec 22 faits seulement (le notebook conseille au moins 40) et une perte finale de 0,003, le modèle a appris ses réponses par cœur : il généralise mal hors des formulations proches de l'entraînement, et le RAG (passages à 0,5 de similarité) ne suffit pas à le corriger.

## Bonus A — Basculer en direct entre v1 et v2

- 10.1 : `X-Modele` ajouté à la réponse (`app/main.py`, commit `90b2c65`) et affiché sous chaque réponse (`index.html`, commit `a2b08d1`).
- 10.2 : profils `deploy/v1.env` (eps-assistant v1) et `deploy/v2.env` (info-eps v2), commits `8ca2c94` et `5fd4884`.
- 10.3 : `deployer_modele.sh` accepte un profil : `source "${1:-deploy/modele.env}"` (commit `2210537`). Pipeline toujours vert sans argument.
- 10.4 : sur l'instance, `bash deploy/deployer_modele.sh deploy/v1.env && docker compose up -d --no-build` :

```
== Modèle demandé : eps-assistant:v1
Déjà présent dans Ollama : rien à télécharger
== Bascule de l'application sur eps-assistant:v1
 ✔ Container llm-app-1    Started
real    0m1.371s
```

L'en-tête passe à « eps-assistant:v1 » sans recharger la page (interrogation de `/api/health` toutes les 15 s), puis l'index RAG est recalculé (54 passages en 32 s).

![Même question : réponse signée eps-assistant:v1 (bascule directe), puis info-eps:v2 (après le commit de RENDU.md)](rendu/1797430216168_image.png)

**10.5 — Bascule directe ou bascule par commit ?**

- Après le commit de ce `RENDU.md` (qui ne touche pas `deploy/modele.env`), le modèle en service est **info-eps:v2**, même si je venais de basculer à la main sur v1. Le pipeline relance `deploy/deployer_modele.sh` sans argument, donc avec `deploy/modele.env`, qui décrit v2 : il réapplique l'état décrit dans Git et écrase la bascule directe.
- En production, on préfère la bascule par commit : l'état du service est décrit dans le dépôt (une seule source de vérité), chaque changement est tracé (qui, quand, pourquoi), relu et testé par le pipeline, et réversible (re-run d'un ancien run). Une bascule directe est invisible dans Git, n'est pas vérifiée, et disparaît au prochain déploiement : le service ne correspond plus à ce que l'équipe croit avoir déployé. La bascule directe reste utile pour une démonstration ou un dépannage d'urgence, à condition de la reporter ensuite par un commit.


## Nouvelle v2 — eps-guide-info : guide du Génie Informatique

Sujet élargi par rapport à info-eps : la vie étudiante à Polytechnique Sousse, les matières du Génie Informatique (ce que l'on étudie chaque année et à quoi sert chaque matière), les cinq parcours, et des conseils pour choisir son parcours selon ses goûts, en français et en anglais. Sources : pages des parcours et plans d'études 2023-2026 publiés sur polytecsousse.tn.

Notebook Colab : SOURCE = "perso", NOM_MODELE = "eps-guide-info", 56 faits et 5 refus, soit 244 exemples d'entraînement et 61 questions de test.

Avant l'entraînement : rappel moyen 18,4 % (0/10), le modèle invente un « Club de Football » et un club « CIPS ». Après : rappel moyen 79,9 % (7/10 réponses à plus de 80 %). Perte moyenne sur les six époques (entraînement déployé) : 1,589 · 0,247 · 0,051 · 0,011 · 0,004 · 0,002, en 310 s sur une Tesla T4.

Étape 10 : Envoi : 1.9 Go en 29 s vers s3://llm-lab-modeles-053330555159/eps-guide-info/v2/model.gguf

Empreinte : MODEL_SHA256=37ed4137c4a5e0d1201a7d0c975abc39ac8180e33ad8020e1e34b23025daa5d5 (différente de v1 08cf3dd1…, de la voie B 1c66c4ac… et de info-eps 20695492…).

Pipeline : run #28, commit fe8c096 de deploy/modele.env. Étape « Déployer le modèle » : == Modèle demandé : eps-guide-info:v2, téléchargement depuis le registre, /opt/llm/.modele-en-cours.gguf: OK, création dans Ollama. Contrôle final vert.

```
$ curl -s http://ec2-54-89-246-166.compute-1.amazonaws.com/api/health
{"ok":true,"version":"fe8c096","modele":"eps-guide-info:v2","modele_pret":true,"rag":true,"embedding":"bge-m3","embedding_pret":true,"passages":54}
```

Questions posées au modèle en service (même prompt système que l'application, sans RAG, température 0) :

```
Q : Je suis passionné de sécurité et de réseaux, quel parcours me conseilles-tu ?
R : Si tu aimes les réseaux, Linux, comprendre comment on pirate un système et participer à des CTF, choisis Cybersécurité. Le club PolySecurinets est un bon moyen de tester ton intérêt. [35 s]

Q : Data Science ou BI, qu'est-ce qui change ?
R : Data Science & IA vise à construire des modèles qui prédisent (plus de maths et d'algorithmes). Business Intelligence vise à présenter les données aux décideurs (plus de gestion et de tableaux de bord). [19 s]

Q : Explique-moi la matière recherche opérationnelle.
R : La recherche opérationnelle apprend à trouver la meilleure solution à un problème sous contraintes : planning, transport, affectation de ressources, grâce à la programmation linéaire et aux graphes. [17 s]

Q : Comment sont organisés les stages pendant le cycle ingénieur ?
R : Le cycle comprend deux stages en entreprise, en deuxième puis en troisième année, et se termine par le stage de projet de fin d'études (PFE), qui occupe tout le dernier semestre (30 crédits). [18 s]

Q : I enjoy math and Python, which track fits me?
R : If you enjoy math, statistics and AI, choose Data Science & AI. If you like building web and mobile apps, choose Software Engineering. If you like data and business, choose Business Intelligence. [14 s]

Q : Quelle moyenne faut-il pour obtenir le parcours IA ?
R : Je ne connais pas les critères ni le nombre de places pour chaque parcours. Contactez le service admission au (+216) 73 277 877 ou à contact@polytecsousse.tn. [17 s]
```

Ce que montre cette version : avec 56 faits au lieu de 22, le modèle répond à des formulations nouvelles, conseille un parcours selon les goûts, répond en anglais à une question en anglais, et refuse au lieu d'inventer sur ce qu'il ne sait pas (moyenne exigée). Limite observée dans Colab : à « En quelles catégories sont classés les clubs ? », il a répondu par un refus au lieu des quatre domaines appris.

Difficultés rencontrées : l'environnement Colab a été réinitialisé pendant une inactivité, et le fichier GGUF a été perdu ; il a fallu refaire les étapes 0 à 7 (d'où l'intérêt de l'étape 9, la copie dans Google Drive). Une première URL d'envoi a été refusée par S3 (erreur 400) : elle contenait le jeton temporaire de la session CloudShell, qui avait expiré. Une nouvelle URL, utilisée tout de suite, a fonctionné.

### Captures — eps-guide-info v2

Avant l'entraînement (étape 4) : rappel 18,4 %, le modèle invente des clubs.

![Avant l'entraînement](rendu/eps-guide-info-1-avant.jpg)

Entraînement LoRA (étape 5) : six époques, perte finale 0,002.

![Entraînement](rendu/eps-guide-info-2-entrainement.jpg)

Après l'entraînement (étape 6) : rappel 79,9 %, 7/10.

![Après l'entraînement](rendu/eps-guide-info-3-apres.jpg)

Publication dans le registre S3 (étape 10) et contenu de deploy/modele.env.

![Envoi dans S3](rendu/eps-guide-info-4-envoi-s3.jpg)

Pipeline, run #28 : téléchargement depuis le registre et empreinte vérifiée (OK).

![Pipeline](rendu/eps-guide-info-5-pipeline.jpg)

Modèle en service : /api/health et réponses aux six questions.

![Questions](rendu/eps-guide-info-6-questions.jpg)

Interface : en-tête « version f161679 · eps-guide-info:v2 · modèle prêt · RAG prêt ».

![Interface](rendu/eps-guide-info-7-interface.jpg)
