#!/bin/bash
# Reconstruit tout le service LLM Lab sur un compte Learner Lab vide (après un Reset, par exemple).
# À lancer dans le terminal du Learner Lab ou dans CloudShell :
#   curl -fsSL https://raw.githubusercontent.com/saryXXX/llm-lab/main/infra/reconstruire.sh -o reconstruire.sh && bash reconstruire.sh
# Crée, s'ils n'existent pas : le dépôt d'images ECR llm-app, le registre de modèles S3 versionné,
# puis la pile CloudFormation llm-lab (instance, Ollama, RAG et exécuteur GitHub).
# Le code d'accès et le jeton de l'exécuteur sont demandés au clavier : ils n'apparaissent ni à l'écran ni dans l'historique.
set -euo pipefail
export AWS_DEFAULT_REGION=us-east-1
DEPOT_GIT=${DEPOT_GIT:-https://github.com/saryXXX/llm-lab.git}
BRUT=$(echo "$DEPOT_GIT" | sed 's|https://github.com/|https://raw.githubusercontent.com/|; s|\.git$||')/main
COMPTE=$(aws sts get-caller-identity --query Account --output text)
REGISTRE=llm-lab-modeles-$COMPTE
echo "== Compte $COMPTE · région $AWS_DEFAULT_REGION · dépôt $DEPOT_GIT"

echo "== 1/4 Dépôt d'images ECR llm-app"
if aws ecr describe-repositories --repository-names llm-app > /dev/null 2>&1; then echo "déjà présent"
else aws ecr create-repository --repository-name llm-app --query repository.repositoryUri --output text; fi

echo "== 2/4 Registre de modèles s3://$REGISTRE (versionné)"
if aws s3api head-bucket --bucket "$REGISTRE" 2> /dev/null; then echo "déjà présent"
else aws s3api create-bucket --bucket "$REGISTRE" > /dev/null && echo "créé"; fi
aws s3api put-bucket-versioning --bucket "$REGISTRE" --versioning-configuration Status=Enabled
aws s3api get-bucket-versioning --bucket "$REGISTRE" --query Status --output text

echo "== 3/4 Pile CloudFormation llm-lab"
read -rsp "Code d'accès de l'interface (6 caractères au moins) : " CODE; echo
[ ${#CODE} -ge 6 ] || { echo "Code trop court"; exit 1; }
echo "Jeton de l'exécuteur GitHub : $(echo "$DEPOT_GIT" | sed 's|\.git$||')/settings/actions/runners/new"
echo "(la valeur après --token dans la commande ./config.sh ; Entrée seule pour ne pas installer d'exécuteur)"
read -rsp "Jeton : " JETON; echo
curl -fsSL "$BRUT/infra/stack.yaml" -o /tmp/llm-lab-stack.yaml
aws cloudformation deploy --stack-name llm-lab --template-file /tmp/llm-lab-stack.yaml \
  --parameter-overrides "AccessCode=$CODE" "RepoUrl=$DEPOT_GIT" "RunnerToken=$JETON" Rag=1
unset CODE JETON
aws cloudformation describe-stacks --stack-name llm-lab --query "Stacks[0].Outputs" --output table

echo "== 4/4 URL d'envoi du modèle (Colab, étape 10), valable 1 heure"
NOM=${NOM:-eps-guide-lab}; VERSION=${VERSION:-v3}
python3 -c "import boto3" 2> /dev/null || pip3 install -q --user boto3
python3 - "$REGISTRE" "$NOM/$VERSION/model.gguf" <<'FIN'
import sys, boto3
from botocore.config import Config
s3 = boto3.client("s3", region_name="us-east-1", config=Config(signature_version="s3v4"))
print(s3.generate_presigned_url("put_object", Params={"Bucket": sys.argv[1], "Key": sys.argv[2]}, ExpiresIn=3600))
FIN
echo
echo "Fini. L'instance s'installe seule en 5 à 8 minutes (Ollama, llama3.2:3b, bge-m3, exécuteur)."
echo "Copiez l'URL ci-dessus dans la cellule de l'étape 10 du notebook Colab (URL_ENVOI), sans la publier."
