variable "project" {
  type = string
}

variable "env" {
  type = string
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "profile" {
  description = "Perfil SSO que puede asumir terraform_role_arn (TerraformAdmin)"
  type        = string
  default     = "terraform-admin"
}

variable "terraform_role_arn" {
  type = string
}

variable "telegram_chat_id" {
  type = string
}

variable "schedule_expression" {
  description = "Cron en hora de Argentina: cada 10 min, todos los días de 9 a 1"
  type        = string
  default     = "cron(0/10 9-23,0 ? * * *)"
}

variable "schedule_enabled" {
  type    = bool
  default = true
}

variable "log_retention_days" {
  type    = number
  default = 14
}

variable "summary_schedule_expression" {
  description = "Cron en hora de Argentina para el resumen diario (al cierre del horario)"
  type        = string
  default     = "cron(0 1 ? * * *)"
}
