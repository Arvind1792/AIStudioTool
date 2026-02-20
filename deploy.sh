#!/bin/bash

# ==============================
# CONFIGURATION
# ==============================
RESOURCE_GROUP="zz-ai-cert"
LOCATION="eastus2"
LOCATION="eastus2"
ACR_NAME="techradardev"              # Must be globally unique
CONTAINER_APP_NAME="tachradardev"
ENVIRONMENT_NAME="techradar"
IMAGE_NAME="mcp-fastapi"
IMAGE_TAG="latest"
TARGET_PORT=8000

# ==============================
# LOGIN CHECK
# ==============================
echo "Checking Azure login..."
az account show > /dev/null 2>&1
if [ $? -ne 0 ]; then
  echo "You are not logged in. Logging in..."
  az login
fi

# ==============================
# CREATE RESOURCE GROUP
# ==============================
echo "Creating resource group if not exists..."
az group create \
  --name $RESOURCE_GROUP \
  --location $LOCATION \
  --output none

# ==============================
# CREATE ACR (if not exists)
# ==============================
echo "Checking ACR..."
ACR_EXISTS=$(az acr list --resource-group $RESOURCE_GROUP --query "[?name=='$ACR_NAME'].name" -o tsv)

if [ -z "$ACR_EXISTS" ]; then
  echo "Creating Azure Container Registry..."
  az acr create \
    --resource-group $RESOURCE_GROUP \
    --name $ACR_NAME \
    --sku Basic \
    --admin-enabled true \
    --output none
else
  echo "ACR already exists."
fi

# ==============================
# BUILD IMAGE IN ACR
# ==============================
echo "Building image in ACR..."
az acr build \
  --registry $ACR_NAME \
  --image $IMAGE_NAME:$IMAGE_TAG \
  .

# ==============================
# CREATE CONTAINER APPS ENVIRONMENT
# ==============================
echo "Checking Container Apps Environment..."
ENV_EXISTS=$(az containerapp env list \
  --resource-group $RESOURCE_GROUP \
  --query "[?name=='$ENVIRONMENT_NAME'].name" -o tsv)

if [ -z "$ENV_EXISTS" ]; then
  echo "Creating Container Apps Environment..."
  az containerapp env create \
    --name $ENVIRONMENT_NAME \
    --resource-group $RESOURCE_GROUP \
    --location $LOCATION \
    --output none
else
  echo "Environment already exists."
fi

# ==============================
# DEPLOY OR UPDATE CONTAINER APP
# ==============================
echo "Deploying FastAPI container..."

APP_EXISTS=$(az containerapp list \
  --resource-group $RESOURCE_GROUP \
  --query "[?name=='$CONTAINER_APP_NAME'].name" -o tsv)

FULL_IMAGE="$ACR_NAME.azurecr.io/$IMAGE_NAME:$IMAGE_TAG"

if [ -z "$APP_EXISTS" ]; then
  echo "Creating Container App..."
  az containerapp create \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --environment $ENVIRONMENT_NAME \
    --image $FULL_IMAGE \
    --target-port $TARGET_PORT \
    --ingress external \
    --registry-server "$ACR_NAME.azurecr.io" \
    --registry-identity system \
    --cpu 0.5 \
    --memory 1.0Gi
else
  echo "Updating Container App..."
  az containerapp update \
    --name $CONTAINER_APP_NAME \
    --resource-group $RESOURCE_GROUP \
    --image $FULL_IMAGE
fi

# ==============================
# GET APP URL
# ==============================
APP_URL=$(az containerapp show \
  --name $CONTAINER_APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query properties.configuration.ingress.fqdn \
  -o tsv)

echo "===================================="
echo "🚀 Deployment Complete!"
echo "Your FastAPI App URL:"
echo "https://$APP_URL"
echo "===================================="
