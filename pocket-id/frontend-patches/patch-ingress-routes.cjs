#!/usr/bin/env node
'use strict';

const fs = require('node:fs');

const [homePath, authRedirectPath] = process.argv.slice(2);
if (!homePath || !authRedirectPath) {
	throw new Error('Usage: patch-ingress-routes.cjs <routes/+page.ts> <redirection-util.ts>');
}

function countOccurrences(content, needle) {
	return content.split(needle).length - 1;
}

function replaceExact(content, before, after, expectedCount, file) {
	const count = countOccurrences(content, before);
	if (count !== expectedCount) {
		throw new Error(`Unsupported Pocket ID ingress route layout in ${file}: expected ${expectedCount} occurrence(s), got ${count}`);
	}
	return content.replaceAll(before, after);
}

function patchFile(path, importBefore, importAfter, replacements) {
	let content = fs.readFileSync(path, 'utf8');
	const alreadyPatched = replacements.every(({ after }) => content.includes(after));
	if (alreadyPatched && content.includes(importAfter)) return;
	if (replacements.some(({ after }) => content.includes(after)) || content.includes(importAfter)) {
		throw new Error(`Partially patched Pocket ID ingress routes in ${path}; refusing an ambiguous rewrite`);
	}

	content = replaceExact(content, importBefore, importAfter, 1, path);
	for (const replacement of replacements) {
		content = replaceExact(content, replacement.before, replacement.after, replacement.count ?? 1, path);
	}
	fs.writeFileSync(path, content);
}

patchFile(
	homePath,
	"import { redirect } from '@sveltejs/kit';",
	"import { resolve } from '$app/paths';\nimport { redirect } from '@sveltejs/kit';",
	[
		{
			before: "return redirect(302, '/login');",
			after: "return redirect(302, resolve('/login'));"
		}
	]
);

patchFile(
	authRedirectPath,
	"import type { AppConfig } from '#lib/types/application-configuration.type.ts';",
	"import { resolve } from '$app/paths';\nimport type { AppConfig } from '#lib/types/application-configuration.type.ts';",
	[
		{
			before: "return `/login?redirect=${encodeURIComponent(redirect)}`;",
			after: "return `${resolve('/login')}?redirect=${encodeURIComponent(redirect)}`;"
		},
		{
			before: "return '/settings';",
			after: "return resolve('/settings');",
			count: 2
		},
		{
			before: "return '/settings/account';",
			after: "return resolve('/settings/account');"
		}
	]
);
