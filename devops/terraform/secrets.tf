# AWS Secrets Manager for sensitive data
resource "aws_secretsmanager_secret" "postgres_password" {
  name                    = "${var.cluster_name}-postgres-password"
  recovery_window_in_days = 7
  kms_key_id              = aws_kms_key.secrets.arn

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-postgres-password"
    }
  )
}

resource "aws_secretsmanager_secret_version" "postgres_password" {
  secret_id     = aws_secretsmanager_secret.postgres_password.id
  secret_string = random_password.postgres_password.result
}

resource "random_password" "postgres_password" {
  length  = 32
  special = true
}

# JWT Secret for Supabase
resource "aws_secretsmanager_secret" "jwt_secret" {
  name                    = "${var.cluster_name}-jwt-secret"
  recovery_window_in_days = 7
  kms_key_id              = aws_kms_key.secrets.arn

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-jwt-secret"
    }
  )
}

resource "aws_secretsmanager_secret_version" "jwt_secret" {
  secret_id     = aws_secretsmanager_secret.jwt_secret.id
  secret_string = random_password.jwt_secret.result
}

resource "random_password" "jwt_secret" {
  length  = 64
  special = false
}

# Keycloak Admin Password
resource "aws_secretsmanager_secret" "keycloak_admin_password" {
  name                    = "${var.cluster_name}-keycloak-admin-password"
  recovery_window_in_days = 7
  kms_key_id              = aws_kms_key.secrets.arn

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-keycloak-admin-password"
    }
  )
}

resource "aws_secretsmanager_secret_version" "keycloak_admin_password" {
  secret_id     = aws_secretsmanager_secret.keycloak_admin_password.id
  secret_string = random_password.keycloak_admin_password.result
}

resource "random_password" "keycloak_admin_password" {
  length  = 32
  special = true
}

# MinIO Root Password
resource "aws_secretsmanager_secret" "minio_root_password" {
  name                    = "${var.cluster_name}-minio-root-password"
  recovery_window_in_days = 7
  kms_key_id              = aws_kms_key.secrets.arn

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-minio-root-password"
    }
  )
}

resource "aws_secretsmanager_secret_version" "minio_root_password" {
  secret_id     = aws_secretsmanager_secret.minio_root_password.id
  secret_string = random_password.minio_root_password.result
}

resource "random_password" "minio_root_password" {
  length  = 32
  special = false
}

# Grafana Admin Password
resource "aws_secretsmanager_secret" "grafana_admin_password" {
  name                    = "${var.cluster_name}-grafana-admin-password"
  recovery_window_in_days = 7
  kms_key_id              = aws_kms_key.secrets.arn

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-grafana-admin-password"
    }
  )
}

resource "aws_secretsmanager_secret_version" "grafana_admin_password" {
  secret_id     = aws_secretsmanager_secret.grafana_admin_password.id
  secret_string = random_password.grafana_admin_password.result
}

resource "random_password" "grafana_admin_password" {
  length  = 32
  special = true
}

# KMS key for Secrets Manager encryption
resource "aws_kms_key" "secrets" {
  description             = "KMS key for Secrets Manager encryption"
  deletion_window_in_days = 10
  enable_key_rotation     = true

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-secrets-encryption-key"
    }
  )
}

resource "aws_kms_alias" "secrets" {
  name          = "alias/${var.cluster_name}-secrets"
  target_key_id = aws_kms_key.secrets.key_id
}

# IAM role for external-secrets operator
resource "aws_iam_role" "external_secrets" {
  name = "${var.cluster_name}-external-secrets"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Federated = module.eks.oidc_provider_arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "${replace(module.eks.cluster_oidc_issuer_url, "https://", "")}:sub" = "system:serviceaccount:external-secrets-system:external-secrets"
            "${replace(module.eks.cluster_oidc_issuer_url, "https://", "")}:aud" = "sts.amazonaws.com"
          }
        }
      }
    ]
  })

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-external-secrets"
    }
  )
}

resource "aws_iam_role_policy" "external_secrets" {
  name = "${var.cluster_name}-external-secrets"
  role = aws_iam_role.external_secrets.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "secretsmanager:GetSecretValue",
          "secretsmanager:DescribeSecret"
        ]
        Resource = [
          aws_secretsmanager_secret.postgres_password.arn,
          aws_secretsmanager_secret.jwt_secret.arn,
          aws_secretsmanager_secret.keycloak_admin_password.arn,
          aws_secretsmanager_secret.minio_root_password.arn,
          aws_secretsmanager_secret.grafana_admin_password.arn
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "kms:Decrypt",
          "kms:DescribeKey"
        ]
        Resource = aws_kms_key.secrets.arn
      }
    ]
  })
}

# SecretStore configuration for external-secrets
resource "kubernetes_manifest" "secret_store" {
  manifest = {
    apiVersion = "external-secrets.io/v1beta1"
    kind       = "SecretStore"
    metadata = {
      name      = "aws-secrets-manager"
      namespace = "clinivault"
    }
    spec = {
      provider = {
        aws = {
          service = "SecretsManager"
          region  = var.aws_region
          auth = {
            jwt = {
              serviceAccountRef = {
                name = "external-secrets"
              }
            }
          }
        }
      }
    }
  }

  depends_on = [
    helm_release.external_secrets
  ]
}

# ExternalSecret for PostgreSQL password
resource "kubernetes_manifest" "postgres_external_secret" {
  manifest = {
    apiVersion = "external-secrets.io/v1beta1"
    kind       = "ExternalSecret"
    metadata = {
      name      = "postgres-secret"
      namespace = "clinivault"
    }
    spec = {
      refreshInterval = "1h"
      secretStoreRef = {
        name = "aws-secrets-manager"
        kind = "SecretStore"
      }
      target = {
        name           = "postgres-secret"
        creationPolicy = "Owner"
      }
      data = [
        {
          secretKey = "postgres-password"
          remoteRef = {
            key = aws_secretsmanager_secret.postgres_password.name
          }
        }
      ]
    }
  }

  depends_on = [
    kubernetes_manifest.secret_store
  ]
}
