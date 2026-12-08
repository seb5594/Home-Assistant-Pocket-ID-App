-- Pocket ID upgrade v3.11.0, commit ed5a8d6a693d1918b01a82fa1a4c41a5ffe37063.
-- Kept here for the narrowly scoped repair of databases handed over by v3.10.0.
ALTER TABLE oidc_clients RENAME TO clients;
ALTER TABLE oidc_clients_allowed_user_groups RENAME TO clients_allowed_user_groups;
ALTER TABLE oidc_clients_allowed_apis RENAME TO clients_allowed_apis;
ALTER TABLE oidc_clients_allowed_api_permissions RENAME TO clients_allowed_api_permissions;
ALTER TABLE user_authorized_oidc_clients RENAME TO user_authorized_clients;
ALTER TABLE oidc_claim_mapping_policies RENAME TO claim_mapping_policies;
ALTER TABLE oidc_custom_scopes RENAME TO custom_scopes;
ALTER TABLE clients_allowed_user_groups RENAME COLUMN oidc_client_id TO client_id;
ALTER TABLE clients_allowed_apis RENAME COLUMN oidc_client_id TO client_id;
ALTER TABLE clients_allowed_api_permissions RENAME COLUMN oidc_client_id TO client_id;
ALTER TABLE scim_service_providers RENAME COLUMN oidc_client_id TO client_id;
DROP INDEX idx_oidc_clients_allowed_apis_api_id;
CREATE INDEX idx_clients_allowed_apis_api_id ON clients_allowed_apis(api_id);
DROP INDEX idx_oidc_claim_mapping_policies_default;
CREATE UNIQUE INDEX idx_claim_mapping_policies_default ON claim_mapping_policies (is_default) WHERE is_default;
