#   -------------------------------------------------------------
#   Terraform :: OpenBao :: Backups
#   - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
#   Project:        Nasqueron
#   License:        BSD-2-Clause
#   Provider:       Vault / OpenBao
#   Target:         complector.nasqueron.drake
#   -------------------------------------------------------------

locals {
  backups = {
    "backup-darak-windriver" = {
      secret_id_bound_cidrs = ["172.27.27.35/32"] # WindRiver
    }
  }
}

resource "vault_policy" "backups" {
  for_each = local.backups

  name   = each.key
  policy = file("${path.module}/policies/${each.key}.hcl")
}

module "backups_approle" {
  for_each = local.backups
  source   = "./modules/app_credentials"

  role_name = each.key
  policies  = [vault_policy.backups[each.key].name]

  secret_id_bound_cidrs = each.value.secret_id_bound_cidrs

  # Each run reads both S3 keys in one request.
  token_no_default_policy = true
  token_num_uses          = 1

  kv_mount = "ops"
  kv_path  = "secrets/backups/approle/${each.key}"
}
