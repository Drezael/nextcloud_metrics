/**
 * SPDX-FileCopyrightText: 2026 The Metrics app authors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
import { createAppConfig } from '@nextcloud/vite-config'
import { join } from 'node:path'

// Output: js/metrics-main.mjs (+ license and CSS files), loaded by the page controller (TASK-008).
export default createAppConfig({
	main: join(import.meta.dirname, 'src', 'main.js'),
}, {
	// Inject component CSS from the entry chunk; no separate css/ files to register.
	inlineCSS: true,
})
