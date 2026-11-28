<!--
  - SPDX-FileCopyrightText: 2026 The Metrics app authors
  - SPDX-License-Identifier: AGPL-3.0-or-later
-->
<script setup>
import NcAppContent from '@nextcloud/vue/components/NcAppContent'
import NcContent from '@nextcloud/vue/components/NcContent'
import NcEmptyContent from '@nextcloud/vue/components/NcEmptyContent'
</script>

<template>
	<!-- Skeleton (TASK-007). Dashboard, table and states follow in TASK-020/021. -->
	<NcContent app-name="metrics">
		<NcAppContent>
			<NcEmptyContent name="Metrics" />
		</NcAppContent>
	</NcContent>
</template>
