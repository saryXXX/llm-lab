"""Faits sur la formation LLM Lab elle-même, pour la v3 de l'assistant (eps-guide-lab).

Même format que MES_FAITS du notebook : (thème, réponse, [4 questions d'entraînement], question de test).
Sources : docs/formation/*.md, docs/evaluation/ et RENDU.md de ce dépôt (mesures de Sary Boukadida, décembre 2026).

Ce fichier sert deux fois :
- le notebook rendu/fine_tuning_v3_colab.ipynb l'ajoute aux 56 faits de eps-guide-info pour l'entraînement ;
- python finetune/donnees_formation.py --rag   écrit la section « Formation LLM Lab » de app/connaissances.md.
"""

FORMATION_FAITS = [
    # ===================== La formation en général =====================
    ("Formation LLM Lab",
     "LLM Lab est une formation pratique qui apprend à mettre en ligne un assistant de discussion sur AWS : un modèle ouvert, Llama 3.2 3B, servi par Ollama sur une instance EC2, avec une API FastAPI et une page web. On y ajoute une infrastructure CloudFormation, un pipeline CI/CD GitHub Actions, un modèle affiné par LoRA et une recherche documentaire (RAG).",
     ["C'est quoi la formation LLM Lab ?", "De quoi parle cette formation ?", "Présente-moi le projet LLM Lab.", "c koi llm lab"],
     "Explique-moi en quelques mots ce qu'on fait dans LLM Lab."),
    ("Formation LLM Lab",
     "La formation compte neuf labs : Lab 0 démarrer le Learner Lab, Lab 1 servir un LLM à la main sur EC2, Lab 2 API et interface web, Lab 3 image dans ECR, Lab 4 CloudFormation, Lab 5 pipeline CI/CD, Lab 6 modèle spécialisé, Lab 7 RAG, Lab 8 mesurer, superviser et nettoyer. Une évaluation suit les labs.",
     ["Quelles sont les étapes de la formation ?", "Liste-moi les labs.", "Combien de labs y a-t-il ?", "les differentes etapes du projet ?"],
     "Quel est le programme de la formation, lab par lab ?"),
    ("Formation LLM Lab",
     "Les neuf labs durent environ 8 heures au total, de 30 à 75 minutes chacun. Ils se suivent dans l'ordre et chacun se termine par un point de contrôle vérifié par l'enseignant.",
     ["Combien de temps dure la formation ?", "Les labs durent combien de temps ?", "Peut-on faire les labs dans le désordre ?", "duree totale des labs"],
     "En combien d'heures fait-on toute la formation ?"),
    ("Formation LLM Lab",
     "Le Learner Lab d'AWS Academy impose ses règles : région us-east-1, instances de taille large au plus et sans GPU, aucun rôle IAM à créer (on utilise LabRole et LabInstanceProfile), des sessions de 4 heures avec des identifiants temporaires, et pas d'accès à Amazon Bedrock. Le budget est de 50 $.",
     ["Quelles sont les contraintes du Learner Lab ?", "Pourquoi on ne peut pas utiliser Bedrock ?", "Quel est le budget AWS de la formation ?", "regles aws academy learner lab"],
     "Quelles limites le Learner Lab impose-t-il aux labs ?"),
    ("Formation LLM Lab",
     "Le modèle tourne sur le processeur d'une t3.large, sans carte graphique : il écrit environ 3 tokens par seconde, soit deux mots par seconde. Une réponse d'une phrase prend 20 à 30 secondes ; ce n'est pas une panne.",
     ["Pourquoi le modèle est-il si lent ?", "Combien de tokens par seconde sur la t3.large ?", "Pourquoi une réponse met 30 secondes ?", "c normal que ca rame ?"],
     "Quelle est la vitesse du modèle sur l'instance et pourquoi ?"),

    # ===================== Lab par lab =====================
    ("Lab 0 et Lab 1",
     "Le Lab 0 démarre le Learner Lab (Start Lab, point vert), ouvre la console en us-east-1, crée le dépôt GitHub llm-lab et ouvre CloudShell. Le Lab 1 lance à la main une instance t3.large Amazon Linux 2023 de 30 Gio, installe Docker et Ollama, télécharge llama3.2:3b et l'interroge avec curl.",
     ["Que fait-on au Lab 0 ?", "Que fait-on au Lab 1 ?", "Comment commence la formation ?", "premier lab c quoi"],
     "Quelles sont les premières étapes de la formation ?"),
    ("Lab 0 et Lab 1",
     "On se connecte à l'instance par Session Manager, sans clé SSH ni mot de passe : le profil LabInstanceProfile donne les droits à l'agent de l'instance. Le port 22 reste fermé et le port 11434 d'Ollama n'écoute que sur 127.0.0.1.",
     ["Comment se connecte-t-on à l'instance ?", "Pourquoi pas de clé SSH ?", "Pourquoi le port 11434 n'est-il pas ouvert ?", "session manager sert a quoi"],
     "Comment accède-t-on à l'instance EC2 sans SSH ?"),
    ("Lab 2",
     "Le Lab 2 place une API FastAPI devant Ollama, avec Docker Compose (un conteneur ollama et un conteneur app). L'API a trois routes : / pour l'interface, /api/health pour l'état et /api/chat, qui renvoie la réponse en flux.",
     ["Que fait-on au Lab 2 ?", "Quelles sont les routes de l'API ?", "Comment est construite l'API ?", "c quoi /api/health"],
     "Comment l'interface web parle-t-elle au modèle ?"),
    ("Lab 2",
     "L'API protège le service : un code d'accès obligatoire, le prompt système ajouté par le serveur (le navigateur n'a pas le droit d'envoyer un message système), et des limites de 20 messages et 4 000 caractères par message.",
     ["Comment l'API est-elle protégée ?", "Pourquoi le navigateur ne peut pas envoyer de message system ?", "Quelles limites a l'API ?", "a quoi sert le code d'acces"],
     "Quelles protections l'API met-elle en place ?"),
    ("Lab 3",
     "Le Lab 3 publie l'image de l'API dans un dépôt Amazon ECR nommé llm-app, avec l'étiquette v1 (environ 60 Mo). Les droits viennent du rôle de l'instance, sans clé AWS. Le modèle de 2 Go n'est pas dans l'image : il reste dans le volume d'Ollama.",
     ["Que fait-on au Lab 3 ?", "À quoi sert ECR ?", "Pourquoi le modèle n'est pas dans l'image Docker ?", "pourquoi tag v1 et pas latest"],
     "Que publie-t-on dans ECR et pourquoi ?"),
    ("Lab 4",
     "Le Lab 4 remplace les gestes manuels par un fichier CloudFormation, infra/stack.yaml : un groupe de sécurité ouvert sur le port 80 et une instance dont le UserData installe tout seul. La pile llm-lab recrée le service en 4 à 5 minutes, sans commande sur l'instance.",
     ["Que fait-on au Lab 4 ?", "À quoi sert CloudFormation ?", "Que contient stack.yaml ?", "c quoi le userdata"],
     "Pourquoi utiliser une pile CloudFormation ?"),
    ("Lab 4",
     "NoEcho masque le code d'accès dans la console et les sorties de CloudFormation, mais ne le chiffre pas : UserData l'écrit en clair dans /opt/llm/.env sur l'instance.",
     ["Que fait l'option NoEcho ?", "Le code d'accès est-il chiffré ?", "NoEcho protège-t-il vraiment le secret ?", "noecho ca cache quoi"],
     "Que cache NoEcho et que ne cache-t-il pas ?"),
    ("Lab 5",
     "Le Lab 5 installe un exécuteur GitHub auto-hébergé sur l'instance, puis active le pipeline .github/workflows/ci-cd.yml. À chaque git push, le job test lance pytest (intégration continue), puis le job deploy construit l'image, la pousse dans ECR, redémarre l'application et vérifie la version sur /api/health (déploiement continu).",
     ["Que fait-on au Lab 5 ?", "Comment fonctionne le pipeline CI/CD ?", "Quelle est la différence entre CI et CD ici ?", "a quoi sert le runner"],
     "Que se passe-t-il après un git push ?"),
    ("Lab 5",
     "On ne met aucune clé AWS dans GitHub : les identifiants du Learner Lab expirent à chaque session et donneraient tous les droits du compte. L'exécuteur auto-hébergé, sur l'instance, hérite du rôle de celle-ci.",
     ["Pourquoi pas de secrets AWS dans GitHub ?", "Pourquoi un exécuteur auto-hébergé ?", "Comment le pipeline a-t-il accès à AWS ?", "ou sont les cles aws du pipeline"],
     "Comment le pipeline déploie-t-il sans identifiants AWS ?"),
    ("Lab 5",
     "Le pipeline bloque les erreurs : avec MAX_CARACTERES à 400 000, le job test est passé au rouge et deploy n'a pas tourné, la version en service n'a pas changé. Pour revenir en arrière, on relance un ancien run vert avec Re-run all jobs.",
     ["Que se passe-t-il si un test échoue ?", "Comment revenir à une version précédente ?", "Le pipeline peut-il bloquer un mauvais commit ?", "rollback comment"],
     "Comment le pipeline protège-t-il le service, et comment fait-on un retour arrière ?"),
    ("Lab 6",
     "Le Lab 6 spécialise le modèle par fine-tuning LoRA dans Google Colab, sur une carte T4 : environ 24 millions de paramètres entraînés (0,75 %), rang 16, six époques. Le modèle est ensuite fusionné, converti en GGUF, compressé en Q4_K_M (de 6 Go à 2 Go) et créé dans Ollama avec creer_modele.sh.",
     ["Que fait-on au Lab 6 ?", "Comment se fait le fine-tuning ?", "C'est quoi LoRA ?", "etapes du fine tuning colab"],
     "Comment a-t-on spécialisé le modèle ?"),
    ("Lab 6",
     "Sur 5 questions jamais vues, llama3.2:3b retrouvait 40,7 % des informations attendues et eps-assistant, le modèle affiné, 100 %, à la même vitesse (environ 3 tokens par seconde). Le modèle affiné inventait encore sur des questions hors de ses données, comme l'internat.",
     ["Quel gain apporte le fine-tuning ?", "Quels résultats au Lab 6 ?", "Le modèle affiné est-il meilleur ?", "rappel avant apres fine tuning"],
     "Combien le fine-tuning a-t-il amélioré les réponses ?"),
    ("Lab 6",
     "LoRA ne change que la valeur de certains poids, qui sont ensuite fusionnés dans le modèle : même architecture, même nombre de paramètres et même quantification. Le modèle affiné a donc la même taille et la même vitesse que l'original.",
     ["Pourquoi le modèle affiné n'est-il pas plus gros ?", "Le fine-tuning ralentit-il le modèle ?", "Pourquoi même taille après LoRA ?", "lora change la taille ?"],
     "Pourquoi le modèle affiné a-t-il la même taille et la même vitesse ?"),
    ("Lab 6",
     "On mesure sur une cinquième formulation, jamais vue à l'entraînement : sur les phrases apprises, le modèle pourrait réciter par cœur. Une formulation nouvelle vérifie qu'il a appris l'information et pas le texte.",
     ["Pourquoi tester sur des questions jamais vues ?", "À quoi sert le fichier test.jsonl ?", "Comment savoir si le modèle a vraiment appris ?", "pourquoi une 5e formulation"],
     "Pourquoi évaluer le modèle sur des questions qu'il n'a pas vues ?"),
    ("Lab 7",
     "Le RAG découpe app/connaissances.md en passages, un par paragraphe, et calcule leurs embeddings avec bge-m3. À chaque question, il retient les 3 passages les plus proches au-dessus d'un seuil de 0,45 et les ajoute au prompt système ; l'interface affiche ces sources.",
     ["Que fait-on au Lab 7 ?", "Comment fonctionne le RAG ?", "C'est quoi un embedding ?", "a quoi sert bge-m3"],
     "Explique-moi le RAG du projet."),
    ("Lab 7",
     "Avec le RAG, llama3.2:3b est passé de 40,7 % à 75,6 % d'informations retrouvées, sans aucun entraînement. Le modèle affiné, lui, est resté vers 99 % (100 % sans RAG, 98,9 % avec).",
     ["Quel gain apporte le RAG ?", "Quels résultats au Lab 7 ?", "Le RAG améliore-t-il le modèle de base ?", "rappel avec et sans rag"],
     "Combien le RAG a-t-il amélioré les réponses ?"),
    ("Lab 7",
     "Pour changer une information avec le fine-tuning, il faut refaire les données, réentraîner, convertir et redéployer. Avec le RAG, on modifie connaissances.md et on fait un commit : la session TEF du 14 novembre 2026 a été ajoutée ainsi, en passage 54.",
     ["Quelle différence entre fine-tuning et RAG ?", "Comment mettre à jour les connaissances sans réentraîner ?", "Fine-tuning ou RAG, lequel choisir ?", "rag vs fine tuning"],
     "Si une information change, que faut-il refaire avec le fine-tuning et avec le RAG ?"),
    ("Lab 7",
     "Le seuil de 0,45 écarte les passages hors sujet. À 0, on injecterait toujours trois passages, même pour une question générale ; à 0,9, presque rien ne passerait, car les bons passages sont vers 0,6 à 0,7.",
     ["À quoi sert le seuil de similarité ?", "Pourquoi RAG_SEUIL vaut 0,45 ?", "Que se passe-t-il si le seuil est à 0 ?", "seuil rag trop haut"],
     "Pourquoi le RAG a-t-il un seuil de similarité ?"),
    ("Lab 8",
     "Le Lab 8 mesure la latence seul puis à plusieurs, lit les journaux et la courbe CPU dans l'onglet Monitoring d'EC2, calcule le coût (0,083 $ par heure pour une t3.large), vérifie que le service survit à un arrêt de l'instance, puis supprime tout.",
     ["Que fait-on au Lab 8 ?", "Comment se termine la formation ?", "Comment calculer le coût du service ?", "supervision et nettoyage"],
     "Quel est le contenu du dernier lab ?"),
    ("Formation LLM Lab",
     "Tout le parcours coûte moins de 10 $ sur les 50 $ du Learner Lab. Il faut cliquer End Lab en fin de séance ; une t3.large allumée en continu consommerait les 50 $ en 25 jours environ.",
     ["Combien coûte la formation sur AWS ?", "Comment ne pas dépasser le budget ?", "Que fait End Lab ?", "cout total aws"],
     "Combien d'argent consomme la formation et comment l'économiser ?"),

    # ===================== Évaluation =====================
    ("Évaluation",
     "L'évaluation demande de repartir d'un compte vide et de refaire les labs 4 à 7, puis de créer un registre de modèles S3, de déployer les modèles par le pipeline, de faire un retour arrière, de publier une v2 et de personnaliser l'interface. Deux bonus : la bascule directe entre versions et un fine-tuning personnel.",
     ["En quoi consiste l'évaluation ?", "Que faut-il rendre ?", "Quelles sont les parties de l'évaluation ?", "c quoi les bonus"],
     "Que demande le projet noté ?"),
    ("Évaluation",
     "Le registre de modèles est un bucket S3 versionné, llm-lab-modeles suivi du numéro de compte, rangé par NOM/VERSION/model.gguf. Le modèle n'est pas dans Git : un fichier binaire de 2 Go alourdirait chaque clone et dépasse la limite de 100 Mo de GitHub.",
     ["C'est quoi le registre de modèles ?", "Pourquoi le modèle n'est pas dans GitHub ?", "Où sont stockés les modèles ?", "pourquoi versionner le bucket"],
     "Où range-t-on les fichiers des modèles, et pourquoi pas dans Git ?"),
    ("Évaluation",
     "Le fichier deploy/modele.env décrit le modèle en service : nom, version, emplacement S3, empreinte SHA-256 et prompt système. Le script deploy/deployer_modele.sh, lancé par le pipeline, télécharge le fichier, vérifie l'empreinte, crée le modèle dans Ollama et bascule l'application.",
     ["À quoi sert deploy/modele.env ?", "Comment le pipeline déploie-t-il un modèle ?", "Que fait deployer_modele.sh ?", "changer de modele par commit"],
     "Comment change-t-on le modèle en service ?"),
    ("Évaluation",
     "L'empreinte SHA-256 garantit que le fichier déployé est exactement celui qui a été publié. Si elle diffère, le script supprime le fichier et s'arrête avant de modifier .env : l'ancien modèle reste en service et le job deploy passe au rouge.",
     ["À quoi sert l'empreinte SHA-256 ?", "Que se passe-t-il si le fichier est corrompu ?", "Pourquoi vérifier le hash du modèle ?", "sha256 faux"],
     "Que protège la vérification de l'empreinte ?"),
    ("Évaluation",
     "Colab dépose le modèle dans S3 avec une URL présignée générée dans CloudShell : elle autorise un seul dépôt, à un seul emplacement, pendant une heure. Coller des identifiants AWS dans un notebook donnerait tous les droits du compte : c'est le principe du moindre privilège.",
     ["Comment Colab envoie-t-il le modèle dans S3 ?", "C'est quoi une URL présignée ?", "Pourquoi pas de clés AWS dans Colab ?", "presigned url sert a quoi"],
     "Comment publie-t-on le modèle depuis Colab sans identifiants AWS ?"),
    ("Évaluation",
     "Le retour à v1 a pris 13 secondes pour tout le job : eps-assistant:v1 était encore dans Ollama, donc le script n'a rien téléchargé, il a seulement changé MODEL dans .env et redémarré l'application. Avec 20 versions de 2 Go, le disque de 30 Go serait plein : il faut une politique de rétention.",
     ["Pourquoi le retour arrière est-il si rapide ?", "Combien de temps prend un rollback de modèle ?", "Peut-on garder toutes les versions sur l'instance ?", "rollback v1 13 secondes"],
     "Pourquoi revenir à v1 a-t-il été si rapide ?"),
    ("Évaluation",
     "La bascule directe change le modèle en quelques secondes sur l'instance, mais elle est invisible dans Git et le prochain déploiement l'écrase. En production, on préfère la bascule par commit : le dépôt reste la seule source de vérité, chaque changement est tracé, testé et réversible.",
     ["Bascule directe ou par commit ?", "C'est quoi le bonus A ?", "Pourquoi la bascule directe a disparu après un commit ?", "basculer v1 v2 en direct"],
     "Quelle bascule de modèle préférer en production, et pourquoi ?"),

    # ===================== Les modèles de Sary =====================
    ("Mes modèles",
     "Plusieurs versions ont été déployées : eps-assistant:v1 (le modèle de l'enseignant), mon-assistant:v2 (modèle Colab de l'enseignant), info-eps:v2 (22 faits sur le génie informatique), puis eps-guide-info:v2 (56 faits, vie étudiante, matières et choix du parcours). eps-guide-lab:v3 ajoute la formation LLM Lab.",
     ["Quelles versions du modèle ont été déployées ?", "Quel est l'historique des modèles ?", "C'est quoi info-eps et eps-guide-info ?", "liste des modeles du projet"],
     "Quels modèles se sont succédé dans ce projet ?"),
    ("Mes modèles",
     "info-eps, entraîné sur 22 faits, est passé de 29,6 % à 99,1 % de rappel, mais avec une perte finale de 0,003 il avait appris par cœur et mélangeait les faits sur les questions mal formulées. eps-guide-info, avec 56 faits, est passé de 18,4 % à 79,9 % et généralise mieux : il conseille un parcours et répond en anglais.",
     ["Quels résultats pour info-eps ?", "Quels résultats pour eps-guide-info ?", "Pourquoi plus de faits, c'est mieux ?", "surapprentissage info-eps"],
     "Qu'a-t-on appris en comparant info-eps et eps-guide-info ?"),

    # ===================== Ce que nous avons appris =====================
    ("Ce que nous avons appris",
     "Les principales leçons : décrire l'infrastructure dans un fichier pour la recréer à l'identique, ne jamais mettre de clé AWS dans Git ou dans un notebook, laisser le pipeline tester avant de déployer, mesurer un modèle sur des questions jamais vues, et préférer le RAG pour les informations qui changent.",
     ["Qu'avez-vous appris pendant la formation ?", "Quelles sont les leçons du projet ?", "Que retenir de LLM Lab ?", "ce qu'on a appris"],
     "Quels sont les principaux enseignements de la formation ?"),
    ("Ce que nous avons appris",
     "Difficultés rencontrées : l'environnement Colab s'est réinitialisé et le fichier GGUF a été perdu, d'où la copie dans Google Drive ; une URL d'envoi a été refusée par S3 (erreur 400) car le jeton de CloudShell avait expiré ; et sur Amazon Linux 2023, docker compose --build échoue, il faut docker build puis docker compose up.",
     ["Quelles difficultés avez-vous rencontrées ?", "Quels problèmes pendant le projet ?", "Pourquoi l'envoi vers S3 a échoué ?", "galeres du projet"],
     "Quels obstacles avez-vous dû surmonter ?"),
    ("Ce que nous avons appris",
     "Une question suit ce chemin : le navigateur l'envoie à l'API, qui vérifie le code d'accès, ajoute le prompt système et, si le RAG est actif, les passages trouvés ; Ollama génère la réponse sur l'instance EC2 et l'API la renvoie en flux, avec ses sources et le nom du modèle.",
     ["Quel est le trajet d'une question ?", "Comment fonctionne l'architecture ?", "Que se passe-t-il quand j'envoie un message ?", "architecture du projet"],
     "Décris le parcours d'une question, du navigateur au modèle."),
    ("Ce que nous avons appris",
     "Je suis eps-guide-lab, l'assistant réalisé par Sary Boukadida pendant la formation LLM Lab. Je réponds sur la vie étudiante et le Génie Informatique à Polytechnique Sousse, et sur la formation elle-même : ses labs, ce que nous avons appris et les résultats obtenus.",
     ["Qui es-tu ?", "À quoi sers-tu ?", "Qui t'a créé ?", "tu es quel assistant"],
     "Présente-toi."),

    # ===================== English =====================
    ("English",
     "LLM Lab is a hands-on course on deploying a chat assistant on AWS: Llama 3.2 3B served by Ollama on EC2, a FastAPI API and web page, CloudFormation, a GitHub Actions CI/CD pipeline, a LoRA fine-tuned model and RAG.",
     ["What is LLM Lab?", "What is this course about?", "Describe the project.", "what did you build"],
     "Can you summarize the LLM Lab course?"),
    ("English",
     "We learned to describe infrastructure as code, keep AWS keys out of Git, let the pipeline test before deploying, measure a model on unseen questions, and use RAG for information that changes.",
     ["What did you learn?", "What are the main lessons?", "What should I remember from the course?", "key takeaways"],
     "What were the key lessons of the course?"),
    ("English",
     "The course has nine labs: start the Learner Lab, serve an LLM on EC2, API and web UI, ECR image, CloudFormation, CI/CD pipeline, fine-tuned model, RAG, then measuring and cleanup. A graded project follows.",
     ["What are the steps of the course?", "List the labs.", "How many labs are there?", "course outline"],
     "What are the different stages of the course?"),
    ("English",
     "Fine-tuning teaches the model the facts, but any change means retraining. RAG gives the model the documents at question time, so you just edit connaissances.md and commit.",
     ["Fine-tuning or RAG?", "What is the difference between RAG and fine-tuning?", "When should I use RAG?", "rag vs finetune"],
     "How does RAG compare with fine-tuning here?"),
]

FORMATION_REFUS = [
    ("Je n'ai pas cette information : je ne connais pas les notes de l'évaluation. Demandez à l'enseignant de la formation.",
     ["Quelle note a eu Sary ?", "Combien vaut l'évaluation sur 20 ?", "Quelle est la note du projet ?", "j'ai eu combien"],
     "Quel est le barème de l'évaluation ?"),
    ("Je n'ai pas cette information sur les autres étudiants de la formation. Demandez à l'enseignant.",
     ["Combien d'étudiants ont suivi la formation ?", "Qui d'autre a fait LLM Lab ?", "Quels sont les résultats des autres étudiants ?", "classement des etudiants"],
     "Combien d'étudiants étaient inscrits au cours ?"),
    ("Je ne connais pas la date de fin d'accès au Learner Lab ni le calendrier des séances. Demandez à l'enseignant.",
     ["Quand se termine l'accès au Learner Lab ?", "Quelle est la date limite du rendu ?", "Quand a lieu la prochaine séance ?", "deadline du projet"],
     "Jusqu'à quand peut-on rendre l'évaluation ?"),
    ("I don't have that information. Please ask the course instructor.",
     ["What grade did Sary get?", "When is the project deadline?", "How many students took the course?", "who else did the lab"],
     "What is the grading scale?"),
]


def section_rag():
    """Passages pour app/connaissances.md : un paragraphe par fait, regroupés par thème (sans les refus)."""
    lignes, theme = [], None
    for t, reponse, _, _ in FORMATION_FAITS:
        if t == "English" or reponse.startswith("Je suis"):
            continue                         # bge-m3 est multilingue ; la présentation dépend du modèle en service
        if t != theme:
            lignes.append(f"## {t}" if t.startswith("Formation") else f"## Formation LLM Lab — {t}")
            theme = t
        lignes.append(reponse)
    return "\n\n".join(lignes) + "\n"


if __name__ == "__main__":
    import sys
    for t, rep, qs, qt in FORMATION_FAITS:
        assert len(qs) == 4 and qt and '"' not in rep, rep[:60]
    if "--rag" in sys.argv:
        print(section_rag(), end="")
    else:
        print(f"{len(FORMATION_FAITS)} faits et {len(FORMATION_REFUS)} refus sur la formation")
