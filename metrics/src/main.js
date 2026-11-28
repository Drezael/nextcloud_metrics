/**
 * SPDX-FileCopyrightText: 2026 The Metrics app authors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
import { createApp } from 'vue'
import MetricsApp from './MetricsApp.vue'

// Mount point is rendered by the admin-only page template (TASK-008).
const root = document.getElementById('metrics-app')
if (root) {
	createApp(MetricsApp).mount(root)
}
