// SPDX-License-Identifier: GPL-2.0-only
#include "i18n.h"

#include <stdlib.h>
#include <string.h>

#include "util.h"

#ifdef __SWITCH__
#include <switch/services/set.h>
#endif

extern const char *const i18n_zh_keys[];
extern const char *const i18n_zh_vals[];
extern const int i18n_zh_count;

static bool g_zh;

void i18n_init(void) {
    g_zh = false;
#ifdef __SWITCH__
    if (R_FAILED(setInitialize())) {
        app_log("i18n: setInitialize failed");
        return;
    }
    u64 code = 0;
    Result rc = setGetSystemLanguage(&code);
    if (R_FAILED(rc)) {
        app_log("i18n: setGetSystemLanguage failed (0x%08x)", rc);
        return;
    }
    SetLanguage lang = SetLanguage_ENUS;
    if (R_SUCCEEDED(setMakeLanguage(code, &lang))) {
        g_zh = (lang == SetLanguage_ZHCN || lang == SetLanguage_ZHTW ||
                lang == SetLanguage_ZHHANS || lang == SetLanguage_ZHHANT);
        app_log("i18n: language=%d code=%016llX zh=%d", (int)lang, (unsigned long long)code, (int)g_zh);
    } else {
        /* Fallback: raw LanguageCode string, both byte orders. */
        char s[9] = {0};
        memcpy(s, &code, 8);
        if (!memcmp(s, "zh", 2)) g_zh = true;
        else {
            char r[9] = {0};
            for (int i = 0; i < 8; i++) r[i] = s[7 - i];
            if (!memcmp(r, "zh", 2)) g_zh = true;
        }
        app_log("i18n: raw code=%016llX zh=%d", (unsigned long long)code, (int)g_zh);
    }
#else
    const char *env = getenv("SEEDSWAP_LANG");
    g_zh = env && !strncmp(env, "zh", 2);
#endif
}

bool i18n_zh(void) { return g_zh; }

const char *tr(const char *en) {
    if (!g_zh || !en) return en;
    int lo = 0, hi = i18n_zh_count - 1;
    while (lo <= hi) {
        int mid = lo + (hi - lo) / 2;
        int c = strcmp(i18n_zh_keys[mid], en);
        if (c == 0) return i18n_zh_vals[mid];
        if (c < 0) lo = mid + 1;
        else hi = mid - 1;
    }
    return en;
}
