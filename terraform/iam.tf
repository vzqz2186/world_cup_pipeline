# Trust policy allowing AWS Lambda to assume these roles
data "aws_iam_policy_document" "lambda_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

# Role 1: Scraper Lambda (Write-only to S3 + CloudWatch Logs)
resource "aws_iam_role" "scraper_lambda_role" {
  name               = "wc-scraper-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role_policy" "scraper_s3_write" {
  name = "wc-scraper-s3-write-policy"
  role = aws_iam_role.scraper_lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:PutObject"]
        Resource = "${aws_s3_bucket.wc_data_lake.arn}/*"
      }
    ]
  })
}

# Role 2: DB Loader Lambda (Read-only from S3)
resource "aws_iam_role" "loader_lambda_role" {
  name               = "wc-loader-lambda-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

resource "aws_iam_role_policy" "loader_s3_read" {
  name = "wc-loader-s3-read-policy"
  role = aws_iam_role.loader_lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["s3:GetObject", "s3:ListBucket"]
        Resource = [
          aws_s3_bucket.wc_data_lake.arn,
          "${aws_s3_bucket.wc_data_lake.arn}/*"
        ]
      }
    ]
  })
}