#!/usr/bin/env node
'use strict';

const fs = require('node:fs');

const [configPath] = process.argv.slice(2);
if (!configPath) throw new Error('Usage: patch-ingress-base.cjs <vite.config.ts>');

const marker = "paths: { base: '/__HA_INGRESS_PATH__' },";
let config = fs.readFileSync(configPath, 'utf8');
if (config.includes(marker)) process.exit(0);

const anchor = /^[\t ]*sveltekit\(\{\r?\n/gm;
const matches = [...config.matchAll(anchor)];
if (matches.length !== 1) {
	throw new Error(`Unsupported Pocket ID Vite config: expected one sveltekit({ anchor, got ${matches.length}`);
}

config = config.replace(anchor, (line) => `${line}${line.match(/^[\t ]*/)[0]}\t${marker}\n`);
fs.writeFileSync(configPath, config);
