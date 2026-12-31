// SPDX-License-Identifier: GPL-2.0-only
#pragma once
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Detect the console language. All zh-* languages select Simplified Chinese,
 * everything else falls back to English. */
void i18n_init(void);
bool i18n_zh(void);

/* Translate a UI string literal; returns the input unchanged in English mode
 * or when no translation exists. */
const char *tr(const char *en);

#ifdef __cplusplus
}
#endif
