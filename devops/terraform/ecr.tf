# ECR repository for FHIR-MCP container images
resource "aws_ecr_repository" "fhir_mcp" {
  name                 = "${var.cluster_name}/fhir-mcp"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "KMS"
    kms_key         = aws_kms_key.ecr.arn
  }

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-fhir-mcp"
    }
  )
}

# ECR lifecycle policy to manage old images
resource "aws_ecr_lifecycle_policy" "fhir_mcp" {
  repository = aws_ecr_repository.fhir_mcp.name

  policy = jsonencode({
    rules = [
      {
        rulePriority = 1
        description  = "Keep last 30 images"
        selection = {
          tagStatus     = "tagged"
          tagPrefixList = ["v"]
          countType     = "imageCountMoreThan"
          countNumber   = 30
        }
        action = {
          type = "expire"
        }
      },
      {
        rulePriority = 2
        description  = "Expire untagged images older than 7 days"
        selection = {
          tagStatus   = "untagged"
          countType   = "sinceImagePushed"
          countUnit   = "days"
          countNumber = 7
        }
        action = {
          type = "expire"
        }
      }
    ]
  })
}

# KMS key for ECR encryption
resource "aws_kms_key" "ecr" {
  description             = "KMS key for ECR encryption"
  deletion_window_in_days = 10
  enable_key_rotation     = true

  tags = merge(
    var.tags,
    {
      Name = "${var.cluster_name}-ecr-encryption-key"
    }
  )
}

resource "aws_kms_alias" "ecr" {
  name          = "alias/${var.cluster_name}-ecr"
  target_key_id = aws_kms_key.ecr.key_id
}

# IAM policy for ECR access from EKS
resource "aws_iam_policy" "ecr_access" {
  name        = "${var.cluster_name}-ecr-access"
  description = "Policy for EKS nodes to pull images from ECR"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "ecr:GetAuthorizationToken",
          "ecr:BatchCheckLayerAvailability",
          "ecr:GetDownloadUrlForLayer",
          "ecr:BatchGetImage"
        ]
        Resource = "*"
      }
    ]
  })
}

# Attach ECR policy to node group role
resource "aws_iam_role_policy_attachment" "ecr_access" {
  role       = module.eks.eks_managed_node_groups["general"].iam_role_name
  policy_arn = aws_iam_policy.ecr_access.arn
}
