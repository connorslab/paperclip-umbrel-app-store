// Match the active session key, including redirects, rather than a hostname or tag.
extern DATUM_ENC_KEYS pool_keys;
int datum_pubkey_to_struct(const char *input, DATUM_ENC_KEYS *key);

static bool paperclip_active(void) {
    DATUM_ENC_KEYS expected = {0};
    return datum_protocol_is_active() && !datum_blocktemplates_error &&
        !datum_pubkey_to_struct("@POOL_KEY@", &expected) &&
        !memcmp(expected.pk_ed25519, pool_keys.pk_ed25519, sizeof(expected.pk_ed25519)) &&
        !memcmp(expected.pk_x25519, pool_keys.pk_x25519, sizeof(expected.pk_x25519));
}

static bool paperclip_status(struct buf *buf, const T_DATUM_API_DASH_VARS *stats) {
    return buf_strcat(buf, stats->sjob && paperclip_active() ? "1" : "0");
}

// Called only after the Clients handler has authenticated the viewer.
static enum MHD_Result paperclip_payouts(struct MHD_Connection *connection) {
    if (!paperclip_active()) return datum_api_do_error(connection, MHD_HTTP_CONFLICT);
    json_t *addresses = json_object();
    if (!addresses) return MHD_NO;
    unsigned char script[64];
    if (!datum_config.datum_pool_pass_full_users) {
        const char *address = datum_config.mining_pool_address;
        if (addr_2_output_script(address, script, sizeof(script)))
            json_object_set_new(addresses, address, json_true());
    } else if (global_stratum_app) {
        // Match the gateway's username rules and Prime's split at the first dot.
        for (int t = 0; t < global_stratum_app->max_threads; ++t) {
            for (int c = 0; c < global_stratum_app->max_clients_thread; ++c) {
                const T_DATUM_CLIENT_DATA *client = &global_stratum_app->datum_threads[t].client_data[c];
                const T_DATUM_MINER_DATA *miner = client->app_client_data;
                if (client->fd <= 0 || !miner || !miner->subscribed) continue;
                char name[sizeof(miner->last_auth_username)];
                memcpy(name, miner->last_auth_username, sizeof(name));
                name[sizeof(name)-1] = 0;
                name[strcspn(name, ".")] = 0;
                const char *address = name[0] ? name : datum_config.mining_pool_address;
                if (!json_object_get(addresses, address) && addr_2_output_script(address, script, sizeof(script)))
                    json_object_set_new(addresses, address, json_true());
            }
        }
    }
    char *body = json_dumps(addresses, JSON_COMPACT);
    json_decref(addresses);
    if (!body) return MHD_NO;
    struct MHD_Response *response = MHD_create_response_from_buffer(strlen(body), body, MHD_RESPMEM_MUST_FREE);
    if (!response) { free(body); return MHD_NO; }
    MHD_add_response_header(response, "Content-Type", "application/json");
    return datum_api_submit_uncached_response(connection, MHD_HTTP_OK, response);
}
