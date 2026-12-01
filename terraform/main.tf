terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# 1. Create the S3 Data Lake Bucket
resource "aws_s3_bucket" "wc_data_lake" {
  bucket        = var.bucket_name # Must be globally unique
  force_destroy = true            # Allows terraform destroy even if CSVs exist
}

# 2. Block all public access
resource "aws_s3_bucket_public_access_block" "wc_public_access" {
  bucket                  = aws_s3_bucket.wc_data_lake.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# 3. Enable S3 Versioning
resource "aws_s3_bucket_versioning" "wc_versioning" {
  bucket = aws_s3_bucket.wc_data_lake.id
  versioning_configuration {
    status = "Enabled"
  }
}

# 4. Lifecycle Rule: Keep current version + 2 noncurrent versions (3 total)
resource "aws_s3_bucket_lifecycle_configuration" "wc_lifecycle" {
  bucket     = aws_s3_bucket.wc_data_lake.id
  depends_on = [aws_s3_bucket_versioning.wc_versioning]

  rule {
    id     = "retain-last-3-versions"
    status = "Enabled"

    filter {} # Applies to all objects in the bucket

    noncurrent_version_expiration {
      noncurrent_days           = 1
      newer_noncurrent_versions = 2
    }
  }
}