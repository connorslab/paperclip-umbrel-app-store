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

// A standby miner can stay subscribed without doing work. Use the dashboard's
// three-minute activity window. The public check never returns an address.
static bool paperclip_miners(json_t *addresses) {
    if (!global_stratum_app || !paperclip_active()) return false;
    const uint64_t now = current_time_millis();
    for (int t = 0; t < global_stratum_app->max_threads; ++t) {
        for (int c = 0; c < global_stratum_app->max_clients_thread; ++c) {
            const T_DATUM_CLIENT_DATA *client = &global_stratum_app->datum_threads[t].client_data[c];
            const T_DATUM_MINER_DATA *miner = client->app_client_data;
            if (client->fd <= 0 || !miner || !miner->subscribed ||
                !miner->share_count_accepted || now - miner->stats.last_share_tsms >= 180000) continue;
            // Mirror the gateway's username rules and Prime's first-dot split.
            char name[sizeof(miner->last_auth_username)];
            memcpy(name, miner->last_auth_username, sizeof(name));
            name[sizeof(name)-1] = 0;
            name[strcspn(name, ".")] = 0;
            const char *address = datum_config.datum_pool_pass_full_users && name[0]
                ? name : datum_config.mining_pool_address;
            unsigned char script[64];
            if (!addr_2_output_script(address, script, sizeof(script))) continue;
            if (!addresses) return true;
            json_object_set_new(addresses, address, json_true());
            if (!datum_config.datum_pool_pass_full_users) return true;
        }
    }
    return addresses && json_object_size(addresses);
}

static bool paperclip_status(struct buf *buf, const T_DATUM_API_DASH_VARS *stats) {
    return buf_strcat(buf, stats->sjob && paperclip_miners(NULL) ? "1" : "0");
}

// Called only after the Clients handler has authenticated the viewer.
static enum MHD_Result paperclip_payouts(struct MHD_Connection *connection) {
    json_t *addresses = json_object();
    if (!addresses) return MHD_NO;
    paperclip_miners(addresses);
    char *body = json_dumps(addresses, JSON_COMPACT);
    json_decref(addresses);
    if (!body) return MHD_NO;
    struct MHD_Response *response = MHD_create_response_from_buffer(strlen(body), body, MHD_RESPMEM_MUST_FREE);
    if (!response) { free(body); return MHD_NO; }
    MHD_add_response_header(response, "Content-Type", "application/json");
    return datum_api_submit_uncached_response(connection, MHD_HTTP_OK, response);
}
