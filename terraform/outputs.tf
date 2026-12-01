# outputs.tf
output "s3_bucket_name" {
  value = aws_s3_bucket.wc_data_lake.bucket
}

output "scraper_role_arn" {
  value = aws_iam_role.scraper_lambda_role.arn
}

output "loader_role_arn" {
  value = aws_iam_role.loader_lambda_role.arn
}